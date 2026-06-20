import time
from typing import cast

from ETS2LA.Events import events
from ETS2LA.Plugin import Author, ETS2LAPlugin, PluginDescription
from ETS2LA.Utils.translator import _

from Plugins.AutoParking.settings import settings
from Plugins.AutoParking.ui import SettingsPage


class Plugin(ETS2LAPlugin):
    description = PluginDescription(
        name=_("Auto Parking"),
        version="1.0",
        description=_(
            "Stops the truck cleanly at the destination on arrival and secures "
            "it with the parking brake and hazard lights."
        ),
        modules=["TruckSimAPI", "SDKController"],
        tags=["Base", "Speed Control"],
        fps_cap=15,
    )

    author = Author(
        name="Baptiste-Boin",
        url="https://github.com/Baptiste-Boin",
        icon="https://avatars.githubusercontent.com/u/0?v=4",
    )

    pages = [SettingsPage]

    state = "idle"  # idle / arriving / parking / parked
    has_approached = False

    def imports(self):
        from Modules.SDKController.main import SCSController as Controller

        self.Controller = Controller

    def init(self):
        self.api = self.modules.TruckSimAPI
        self.controller = self.modules.SDKController.SCSController()
        self.controller = cast(self.Controller, self.controller)

    @events.on("takeover")
    def on_takeover(self, event_object, *args, **kwargs):
        self.clear()

    def clear(self):
        self.tags.stop_in = -1
        self.tags.parking_state = "idle"
        self.state = "idle"
        self.has_approached = False

    def press(self, attr: str):
        setattr(self.controller, attr, True)
        time.sleep(1 / 20)
        setattr(self.controller, attr, False)

    def secure_truck(self, api):
        if settings.engage_parking_brake and not api["truckBool"]["parkBrake"]:
            self.press("parkingbrake")
        if settings.hazards_when_parked and not api["truckBool"]["lightsHazard"]:
            self.press("flasher4way")

    def run(self):
        api = self.api.run()
        if not api or "truckFloat" not in api:
            return

        route_distance = api["truckFloat"].get("routeDistance", 0.0)
        speed = abs(api["truckFloat"]["speed"]) * 3.6  # km/h

        # No active GPS route -> nothing to do.
        if route_distance <= 0.5:
            if self.state == "parked":
                self.tags.parking_state = "parked"
                return
            self.clear()
            return

        if route_distance > settings.approach_distance:
            self.has_approached = True  # we are en route, far from the goal
            if self.state != "idle":
                self.clear()
                self.has_approached = True
            self.tags.stop_in = -1
            self.tags.parking_state = "idle"
            return

        # We only park if we actually drove in from further away, otherwise a
        # short route created right next to a company could trigger a false stop.
        if not self.has_approached:
            return

        if route_distance > settings.park_distance:
            if self.state != "arriving":
                self.state = "arriving"
                if settings.announce:
                    self.notify(_("Arriving at destination, slowing down."), "info")
            # Let ACC ease us to a stop right at the destination.
            self.tags.stop_in = max(0.0, route_distance - settings.stop_offset)
            self.tags.parking_state = "arriving"
            return

        # Final stop zone.
        self.tags.stop_in = max(0.0, route_distance - settings.stop_offset)

        if speed <= settings.stopped_speed:
            if self.state != "parked":
                self.secure_truck(api)
                self.state = "parked"
                if settings.announce:
                    self.notify(_("Parked. Have a good break!"), "success")
            self.tags.parking_state = "parked"
        else:
            self.state = "parking"
            self.tags.parking_state = "parking"
