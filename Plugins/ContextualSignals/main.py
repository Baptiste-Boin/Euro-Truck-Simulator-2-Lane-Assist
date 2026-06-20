import math
import time
from typing import cast

from ETS2LA.Plugin import Author, ETS2LAPlugin, PluginDescription
from ETS2LA.Utils.translator import _

from Plugins.ContextualSignals.settings import settings
from Plugins.ContextualSignals.ui import SettingsPage


class Plugin(ETS2LAPlugin):
    description = PluginDescription(
        name=_("Contextual Signals"),
        version="1.0",
        description=_(
            "Honks and flashes the headlights in context: a warning honk on "
            "emergency braking, a thank-you flash after an overtake and "
            "automatic high beams at night."
        ),
        modules=["TruckSimAPI", "Traffic", "SDKController"],
        tags=["Base", "Visual"],
        fps_cap=15,
    )

    author = Author(
        name="Baptiste-Boin",
        url="https://github.com/Baptiste-Boin",
        icon="https://avatars.githubusercontent.com/u/0?v=4",
    )

    pages = [SettingsPage]

    last_action = 0.0
    prev_aeb = False
    prev_overtake = "idle"

    def imports(self):
        from Modules.SDKController.main import SCSController as Controller

        self.Controller = Controller

    def init(self):
        self.api = self.modules.TruckSimAPI
        self.controller = self.modules.SDKController.SCSController()
        self.controller = cast(self.Controller, self.controller)

    def cooled_down(self) -> bool:
        return time.perf_counter() - self.last_action >= settings.cooldown

    def tap(self, attr: str, duration: float = 0.15):
        setattr(self.controller, attr, True)
        time.sleep(duration)
        setattr(self.controller, attr, False)
        self.last_action = time.perf_counter()

    # ------------------------------------------------------------- behaviours
    def handle_warning_honk(self, api):
        aeb = bool(self.tags.merge(self.tags.AEB))
        if settings.warning_honk and aeb and not self.prev_aeb and self.cooled_down():
            self.tap("airhorn" if settings.use_air_horn else "horn", 0.4)
            if settings.announce:
                self.notify(_("Warning honk."), "warning")
        self.prev_aeb = aeb

    def handle_thank_flash(self):
        state = self.tags.merge(self.tags.overtake_state) or "idle"
        if (
            settings.thank_flash
            and self.prev_overtake in ("passing", "returning")
            and state == "idle"
            and self.cooled_down()
        ):
            self.tap("lighthorn", 0.25)
            if settings.announce:
                self.notify(_("Thank-you flash."))
        self.prev_overtake = state

    def is_night(self, api) -> bool:
        try:
            time_abs = api["commonUI"]["timeAbs"]
            hour = int((time_abs / 60) % 24)
        except Exception:
            return False
        start = settings.night_start_hour
        end = settings.night_end_hour
        if start <= end:
            return start <= hour < end
        return hour >= start or hour < end

    def vehicle_near_ahead(self, api) -> bool:
        try:
            tx = api["truckPlacement"]["coordinateX"]
            tz = api["truckPlacement"]["coordinateZ"]
            rotation = api["truckPlacement"]["rotationX"] * 360
            if rotation < 0:
                rotation += 360
            rotation = math.radians(rotation)
        except Exception:
            return True  # be safe, keep beams dipped
        forward = (-math.sin(rotation), -math.cos(rotation))

        vehicles = self.modules.Traffic.run() or []
        for v in vehicles:
            dx = v.position.x - tx
            dz = v.position.z - tz
            longitudinal = dx * forward[0] + dz * forward[1]
            lateral = abs(dx * (-forward[1]) + dz * forward[0])
            if 0 < longitudinal < settings.high_beam_dip_range and lateral < 9:
                return True
        return False

    def handle_high_beams(self, api):
        if not settings.auto_high_beam:
            return
        try:
            high_on = bool(api["truckBool"]["lightsBeamHigh"])
            low_on = bool(api["truckBool"]["lightsBeamLow"])
        except Exception:
            return

        # Only manage beams when the headlights are actually on (it's dark).
        if not (self.is_night(api) and low_on):
            if high_on and self.cooled_down():  # daytime but high beams on -> dip
                self.tap("hblight")
            return

        want_high = not self.vehicle_near_ahead(api)
        if want_high and not high_on and self.cooled_down():
            self.tap("hblight")
        elif not want_high and high_on and self.cooled_down():
            self.tap("hblight")

    def run(self):
        api = self.api.run()
        if not api or "truckBool" not in api:
            return

        self.handle_warning_honk(api)
        self.handle_thank_flash()
        self.handle_high_beams(api)
