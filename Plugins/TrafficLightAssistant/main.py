import math

from ETS2LA.Plugin import Author, ETS2LAPlugin, PluginDescription
from ETS2LA.Utils.translator import _

from Modules.Semaphores.classes import (
    GREEN,
    ORANGE_TO_GREEN,
    ORANGE_TO_RED,
    RED,
)
from Plugins.AR.classes import Circle, Color, Coordinate
from Plugins.Map.utils.math_helpers import IsInFront
from Plugins.TrafficLightAssistant.settings import settings
from Plugins.TrafficLightAssistant.ui import SettingsPage

# States where it is legal / sensible to keep going.
GO_STATES = {GREEN, ORANGE_TO_GREEN}
# States where we should consider stopping.
STOP_STATES = {RED, ORANGE_TO_RED}


class Plugin(ETS2LAPlugin):
    description = PluginDescription(
        name=_("Traffic Light Assistant"),
        version="1.0",
        description=_(
            "Decides whether to stop or go at traffic lights, handling the amber "
            "dilemma zone like a human driver."
        ),
        modules=["TruckSimAPI", "Semaphores"],
        tags=["Base", "Speed Control"],
        fps_cap=15,
    )

    author = Author(
        name="Baptiste-Boin",
        url="https://github.com/Baptiste-Boin",
        icon="https://avatars.githubusercontent.com/u/0?v=4",
    )

    pages = [SettingsPage]

    last_decision = ""

    def init(self):
        self.api = self.modules.TruckSimAPI

    def truck_state(self, api):
        x = api["truckPlacement"]["coordinateX"]
        z = api["truckPlacement"]["coordinateZ"]
        rotation = api["truckPlacement"]["rotationX"] * 360
        if rotation < 0:
            rotation += 360
        rotation = math.radians(rotation)
        speed = abs(api["truckFloat"]["speed"])  # m/s
        return (x, z), rotation, speed

    def nearest_light(self, api):
        lights = self.modules.Semaphores.run() or []
        position, rotation, _speed = self.truck_state(api)

        best = None
        best_distance = settings.detection_range
        for light in lights:
            if getattr(light, "type", "") != "traffic_light":
                continue
            lx, lz = light.position.x, light.position.z
            distance = math.hypot(lx - position[0], lz - position[1])
            if distance > best_distance:
                continue
            if not IsInFront((lx, lz), rotation, position):
                continue
            best = light
            best_distance = distance

        return best, best_distance

    def stopping_distance(self, speed: float) -> float:
        decel = max(0.5, settings.comfort_decel)
        return speed * settings.reaction_time + (speed * speed) / (2 * decel)

    def decide(self, light, distance, speed) -> tuple[bool, str]:
        """Return (should_stop, reason)."""
        state = light.state

        if state in GO_STATES:
            if (
                settings.anticipate_green_end
                and state == GREEN
                and 0 < light.time_left <= settings.green_end_threshold
            ):
                # Green about to end - treat like amber.
                if distance > self.stopping_distance(speed):
                    return True, _("green ending, stopping")
                return False, _("green ending, clearing")
            return False, _("green, going")

        if state == RED:
            return True, _("red, stopping")

        if state == ORANGE_TO_RED:
            if distance > self.stopping_distance(speed):
                return True, _("amber, stopping")
            return False, _("amber, clearing (too close to stop)")

        return False, ""

    def run(self):
        api = self.api.run()
        if not api or "truckPlacement" not in api:
            return

        light, distance = self.nearest_light(api)
        if light is None or light.state not in (GO_STATES | STOP_STATES):
            self.tags.stop_in = -1
            self.tags.traffic_light_decision = "none"
            if settings.visualize:
                self.tags.AR = []
            return

        _position, _rotation, speed = self.truck_state(api)
        should_stop, reason = self.decide(light, distance, speed)

        if should_stop:
            self.tags.stop_in = max(0.0, distance - settings.stop_line_offset)
        else:
            self.tags.stop_in = -1

        self.tags.traffic_light_decision = reason
        if reason and reason != self.last_decision and settings.announce:
            self.notify(_("Traffic light: {reason}").format(reason=reason))
        self.last_decision = reason

        if settings.visualize:
            self.visualize(light, should_stop)

    def visualize(self, light, should_stop):
        color = (
            Color(r=255, g=70, b=70, a=160)
            if should_stop
            else Color(r=90, g=230, b=90, a=160)
        )
        self.tags.AR = [
            Circle(
                center=Coordinate(
                    x=light.position.x, y=light.position.y, z=light.position.z
                ),
                radius=10,
                fill=color,
                color=color,
            )
        ]
