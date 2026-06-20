import math
import time
from typing import cast

from ETS2LA.Plugin import Author, ETS2LAPlugin, PluginDescription
from ETS2LA.Utils.translator import _

from Plugins.Map.classes import Prefab
from Plugins.SmartIndicators.settings import settings
from Plugins.SmartIndicators.ui import SettingsPage


class Plugin(ETS2LAPlugin):
    description = PluginDescription(
        name=_("Smart Indicators"),
        version="1.0",
        description=_(
            "Switches the turn signals on a few seconds before a turn or lane "
            "change and switches them off once the maneuver is complete."
        ),
        modules=["TruckSimAPI", "SDKController"],
        tags=["Base", "Visual"],
        fps_cap=20,
    )

    author = Author(
        name="Baptiste-Boin",
        url="https://github.com/Baptiste-Boin",
        icon="https://avatars.githubusercontent.com/u/0?v=4",
    )

    pages = [SettingsPage]

    # State
    commanded = None  # "left" / "right" / None - what we want on
    active_uid = None  # prefab uid we are currently signalling for
    was_commanding = None  # side we ourselves switched on (to cancel later)
    last_press = 0.0
    was_lane_changing = False

    def imports(self):
        from Modules.SDKController.main import SCSController as Controller

        self.Controller = Controller

    def init(self):
        self.api = self.modules.TruckSimAPI
        self.controller = self.modules.SDKController.SCSController()
        self.controller = cast(self.Controller, self.controller)

    # ------------------------------------------------------------------ utils
    def turn_direction(self, prefab: Prefab, lane: int) -> tuple[str | None, float]:
        """Return ("left"/"right"/None, heading_change_degrees) for a prefab route."""
        try:
            routes = prefab.nav_routes
            if not routes:
                return None, 0.0
            if lane is None or lane < 0 or lane >= len(routes):
                lane = 0
            points = routes[lane].points
        except Exception:
            return None, 0.0

        if not points or len(points) < 4:
            return None, 0.0

        # Use a few points at each end to get stable entry / exit directions.
        step = max(1, len(points) // 6)
        ax, az = points[0].x, points[0].z
        bx, bz = points[step].x, points[step].z
        cx, cz = points[-1 - step].x, points[-1 - step].z
        dx, dz = points[-1].x, points[-1].z

        in_vec = (bx - ax, bz - az)
        out_vec = (dx - cx, dz - cz)

        in_ang = math.atan2(in_vec[1], in_vec[0])
        out_ang = math.atan2(out_vec[1], out_vec[0])
        delta = math.degrees(out_ang - in_ang)
        while delta > 180:
            delta -= 360
        while delta < -180:
            delta += 360

        if abs(delta) < settings.turn_threshold:
            return None, delta

        # cross product sign of (in x out) tells the rotation direction.
        cross = in_vec[0] * out_vec[1] - in_vec[1] * out_vec[0]
        direction = "left" if cross > 0 else "right"
        if settings.invert_direction:
            direction = "right" if direction == "left" else "left"
        return direction, delta

    def desired_for_turn(self, api: dict):
        prefab = self.tags.merge(self.tags.next_intersection)
        if not isinstance(prefab, Prefab):
            return None, None

        distance = self.tags.merge(self.tags.next_intersection_distance)
        lane = self.tags.merge(self.tags.next_intersection_lane)
        try:
            distance = float(distance)
        except (TypeError, ValueError):
            return None, None

        speed = max(0.1, abs(api["truckFloat"]["speed"]))  # m/s
        if speed * 3.6 > settings.max_turn_speed:
            return None, prefab.uid

        time_to_turn = distance / speed
        if time_to_turn > settings.lead_time:
            return None, prefab.uid  # not close enough yet

        direction, _delta = self.turn_direction(prefab, lane)
        return direction, prefab.uid

    # --------------------------------------------------------------- blinkers
    def telemetry_state(self, api: dict):
        try:
            left = bool(api["truckBool"]["blinkerLeftActive"])
            right = bool(api["truckBool"]["blinkerRightActive"])
        except Exception:
            return False, False
        return left, right

    def press(self, side: str):
        now = time.perf_counter()
        if now - self.last_press < settings.press_cooldown:
            return
        self.last_press = now
        attr = "lblinker" if side == "left" else "rblinker"
        setattr(self.controller, attr, True)
        time.sleep(1 / 20)
        setattr(self.controller, attr, False)

    def apply(self, desired, api: dict):
        """Drive the physical blinkers to match `desired` (left/right/None).

        To stay out of the way of manual lane changes and the overtake plugin,
        we only ever switch *off* a blinker that we ourselves switched on.
        """
        left, right = self.telemetry_state(api)

        if desired == "left":
            if not left:
                self.press("left")
            self.was_commanding = "left"
        elif desired == "right":
            if not right:
                self.press("right")
            self.was_commanding = "right"
        else:  # want our own signal off, leave other plugins' signals alone
            if self.was_commanding == "left" and left:
                self.press("left")
            elif self.was_commanding == "right" and right:
                self.press("right")
            self.was_commanding = None

    # -------------------------------------------------------------------- run
    def run(self):
        api = self.api.run()
        if not api or "truckBool" not in api:
            return

        # 1) Turn signalling at intersections (the main feature).
        desired, uid = self.desired_for_turn(api)

        if desired is not None:
            if self.commanded != desired or self.active_uid != uid:
                self.commanded = desired
                self.active_uid = uid
                if settings.announce:
                    self.notify(
                        _("Indicating {side} for the upcoming turn.").format(
                            side=_(desired)
                        )
                    )
        elif self.active_uid is not None and uid != self.active_uid:
            # We passed the intersection we were signalling for -> cut.
            self.commanded = None
            self.active_uid = None

        # 2) Lane change clean-up: make sure the blinker is off once a lane
        #    change finishes (the Map plugin turns it on, we guarantee the
        #    "switch off after" part).
        if settings.manage_lane_changes:
            status = self.tags.merge(self.tags.lane_change_status)
            lane_changing = isinstance(status, str) and status.startswith("executing")
            if self.was_lane_changing and not lane_changing and self.commanded is None:
                self.commanded = None  # ensure off; apply() will cancel any blinker
            self.was_lane_changing = lane_changing
            # While a lane change runs we leave the blinkers to whatever is on.
            if lane_changing:
                self.tags.smart_indicator = "lane_change"
                return

        self.tags.smart_indicator = self.commanded or "off"
        self.apply(self.commanded, api)
