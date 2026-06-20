import math
import time
from typing import cast

from ETS2LA.Events import events
from ETS2LA.Plugin import Author, ETS2LAPlugin, PluginDescription
from ETS2LA.Utils.translator import _

from Modules.Traffic.classes import Vehicle
from Plugins.SmartOvertake.settings import settings
from Plugins.SmartOvertake.ui import SettingsPage


class Plugin(ETS2LAPlugin):
    description = PluginDescription(
        name=_("Smart Overtaking"),
        version="1.0",
        description=_(
            "Detects slower vehicles ahead and overtakes them when the passing "
            "lane is clear, then pulls back in once safely past."
        ),
        modules=["TruckSimAPI", "Traffic", "SDKController"],
        tags=["Base", "Steering"],
        fps_cap=10,
    )

    author = Author(
        name="Baptiste-Boin",
        url="https://github.com/Baptiste-Boin",
        icon="https://avatars.githubusercontent.com/u/0?v=4",
    )

    pages = [SettingsPage]

    state = "idle"  # idle / pulling_out / passing / returning
    overtaken_id = None
    started_at = 0.0
    last_press = 0.0

    def imports(self):
        from Modules.SDKController.main import SCSController as Controller

        self.Controller = Controller

    def init(self):
        self.api = self.modules.TruckSimAPI
        self.controller = self.modules.SDKController.SCSController()
        self.controller = cast(self.Controller, self.controller)

    @events.on("takeover")
    def on_takeover(self, event_object, *args, **kwargs):
        self.reset_state()

    def reset_state(self):
        self.state = "idle"
        self.overtaken_id = None
        self.tags.overtake_state = "idle"

    # ----------------------------------------------------------------- geometry
    def frames(self, api):
        tx = api["truckPlacement"]["coordinateX"]
        tz = api["truckPlacement"]["coordinateZ"]
        rotation = api["truckPlacement"]["rotationX"] * 360
        if rotation < 0:
            rotation += 360
        rotation = math.radians(rotation)
        forward = (-math.sin(rotation), -math.cos(rotation))
        # 90 degrees CCW of forward.
        left = (-forward[1], forward[0])
        # Passing lane direction depends on which side we drive on.
        if settings.traffic_side == "Right":
            passing = left
        else:
            passing = (-left[0], -left[1])
        return (tx, tz), forward, passing

    def project(self, vehicle, origin, forward, passing):
        dx = vehicle.position.x - origin[0]
        dz = vehicle.position.z - origin[1]
        longitudinal = dx * forward[0] + dz * forward[1]
        lateral = dx * passing[0] + dz * passing[1]
        return longitudinal, lateral

    # ------------------------------------------------------------------ helpers
    def all_vehicles(self) -> list[Vehicle]:
        vehicles = self.modules.Traffic.run() or []
        extra = self.tags.merge(self.tags.vehicles)
        if extra:
            try:
                vehicles = vehicles + [
                    self.modules.Traffic.create_vehicle_from_dict(v) for v in extra
                ]
            except Exception:
                pass
        return vehicles

    def find_vehicle(self, vehicles, vid):
        for v in vehicles:
            if v.id == vid:
                return v
        return None

    def lead_vehicle(self, vehicles, origin, forward, passing, speed):
        best = None
        best_long = settings.trigger_distance
        for v in vehicles:
            longitudinal, lateral = self.project(v, origin, forward, passing)
            if longitudinal <= 2 or longitudinal > settings.trigger_distance:
                continue
            if abs(lateral) > settings.lane_min:
                continue  # not in our lane
            if longitudinal < best_long:
                best_long = longitudinal
                best = v
        return best

    def passing_lane_clear(self, vehicles, origin, forward, passing, speed):
        for v in vehicles:
            longitudinal, lateral = self.project(v, origin, forward, passing)
            if not (settings.lane_min <= lateral <= settings.lane_max):
                continue
            if -settings.gap_behind <= longitudinal <= settings.gap_ahead:
                return False
            # Fast approacher from behind in the passing lane.
            if longitudinal < 0:
                closing = v.speed - speed
                if closing > settings.max_closing_speed and longitudinal > -120:
                    return False
        return True

    def return_lane_clear(self, vehicles, origin, forward, passing):
        for v in vehicles:
            longitudinal, lateral = self.project(v, origin, forward, passing)
            # Original lane is now on the opposite side (negative lateral).
            if not (-settings.lane_max <= lateral <= -settings.lane_min):
                continue
            if -settings.return_clearance <= longitudinal <= settings.gap_ahead:
                return False
        return True

    def press(self, side: str):
        now = time.perf_counter()
        if now - self.last_press < 0.5:
            return
        self.last_press = now
        attr = "lblinker" if side == "left" else "rblinker"
        setattr(self.controller, attr, True)
        time.sleep(1 / 20)
        setattr(self.controller, attr, False)

    @property
    def passing_blinker(self):
        return "left" if settings.traffic_side == "Right" else "right"

    @property
    def return_blinker(self):
        return "right" if settings.traffic_side == "Right" else "left"

    def indicating(self, api, side):
        key = "blinkerLeftActive" if side == "left" else "blinkerRightActive"
        try:
            return bool(api["truckBool"][key])
        except Exception:
            return False

    # ---------------------------------------------------------------------- run
    def run(self):
        api = self.api.run()
        if not api or "truckPlacement" not in api:
            return

        speed = abs(api["truckFloat"]["speed"])  # m/s
        target = api["truckFloat"]["speedLimit"]
        if target <= 0:
            target = speed
        origin, forward, passing = self.frames(api)
        vehicles = self.all_vehicles()

        self.tags.overtake_state = self.state

        if self.state == "idle":
            self.try_start_overtake(
                api, vehicles, origin, forward, passing, speed, target
            )
        else:
            self.progress_overtake(api, vehicles, origin, forward, passing, speed)

    def try_start_overtake(
        self, api, vehicles, origin, forward, passing, speed, target
    ):
        if speed * 3.6 < settings.min_speed:
            return

        intersection = self.tags.merge(self.tags.next_intersection_distance)
        try:
            if 0 <= float(intersection) < settings.intersection_clearance:
                return
        except (TypeError, ValueError):
            pass

        road_type = self.tags.merge(self.tags.road_type)
        if road_type not in ("highway", "normal"):
            return

        lead = self.lead_vehicle(vehicles, origin, forward, passing, speed)
        if lead is None:
            return

        if lead.speed * 3.6 > target * 3.6 - settings.slow_margin:
            return  # not slow enough to bother

        if self.indicating(api, "left") or self.indicating(api, "right"):
            return  # already signalling something, don't interfere

        if not self.passing_lane_clear(vehicles, origin, forward, passing, speed):
            return

        self.press(self.passing_blinker)
        self.state = "pulling_out"
        self.overtaken_id = lead.id
        self.started_at = time.perf_counter()
        if settings.announce:
            self.notify(_("Overtaking a slower vehicle."), "info")

    def progress_overtake(self, api, vehicles, origin, forward, passing, speed):
        elapsed = time.perf_counter() - self.started_at
        overtaken = self.find_vehicle(vehicles, self.overtaken_id)

        # Track whether we are past the vehicle we set out to overtake.
        past = True
        if overtaken is not None:
            longitudinal, _lat = self.project(overtaken, origin, forward, passing)
            past = longitudinal < -settings.return_clearance

        if self.state in ("pulling_out", "passing"):
            self.state = "passing"
            if past and self.return_lane_clear(vehicles, origin, forward, passing):
                self.press(self.return_blinker)
                self.state = "returning"
                if settings.announce:
                    self.notify(_("Overtake complete, pulling back in."), "success")
            elif elapsed > settings.abort_timeout:
                # Could not get past in time - abort back to our lane if clear.
                if self.return_lane_clear(vehicles, origin, forward, passing):
                    self.press(self.return_blinker)
                self.state = "returning"
                if settings.announce:
                    self.notify(_("Overtake aborted."), "warning")

        elif self.state == "returning":
            status = self.tags.merge(self.tags.lane_change_status)
            still_changing = isinstance(status, str) and status.startswith("executing")
            if not still_changing and not (
                self.indicating(api, "left") or self.indicating(api, "right")
            ):
                self.reset_state()
