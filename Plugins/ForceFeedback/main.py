import time

from ETS2LA.Events import events
from ETS2LA.Plugin import Author, ETS2LAPlugin, PluginDescription
from ETS2LA.Utils.translator import _

from Plugins.ForceFeedback.backends import create_backend
from Plugins.ForceFeedback.controls import toggle_ffb
from Plugins.ForceFeedback.settings import settings
from Plugins.ForceFeedback.ui import SettingsPage


class Plugin(ETS2LAPlugin):
    description = PluginDescription(
        name=_("Force Feedback"),
        version="1.0",
        description=_(
            "Servo a physical steering wheel (Logitech G29 and friends) towards "
            "the steering angle ETS2LA computes. The wheel turns itself to follow "
            "the autosteer and you feel the curves through it."
        ),
        modules=["TruckSimAPI"],
        tags=["Base", "Steering"],
        fps_cap=120,  # FFB feels best at a high, steady update rate.
    )

    author = Author(
        name="Baptiste-Boin",
        url="https://github.com/Baptiste-Boin",
        icon="https://avatars.githubusercontent.com/u/0?v=4",
    )

    controls = [toggle_ffb]
    pages = [SettingsPage]

    enabled = True
    backend = None
    backend_name = "none"

    last_position = 0.0
    last_time = 0.0
    notified_no_hw = False

    def init(self):
        self.api = self.modules.TruckSimAPI
        self.create_backend()
        self.last_time = time.perf_counter()
        self.tags.status = {"ForceFeedback": self.enabled}

    def create_backend(self):
        if self.backend is not None:
            try:
                self.backend.close()
            except Exception:
                pass

        device = settings.device.strip() or None
        self.backend = create_backend(settings.backend, device)
        self.backend_name = self.backend.name

        if self.backend_name == "none" and not self.notified_no_hw:
            self.notify(
                _(
                    "Force Feedback: no compatible wheel / driver found. The "
                    "plugin will stay idle until one is available."
                ),
                "warning",
            )
            self.notified_no_hw = True
        elif self.backend_name != "none":
            self.notify(
                _("Force Feedback active using the {backend} backend.").format(
                    backend=self.backend_name
                ),
                "success",
            )
            self.notified_no_hw = False

    @events.on("toggle_ffb")
    def on_toggle(self, event_object, state: bool):
        if not state:
            return  # ignore the key-release callback
        self.enabled = not self.enabled
        self.tags.status = {"ForceFeedback": self.enabled}
        if not self.enabled and self.backend is not None:
            self.relax_wheel()
        self.notify(
            _("Force Feedback {state}.").format(
                state=_("enabled") if self.enabled else _("disabled")
            ),
            "info",
        )

    @events.on("takeover")
    def on_takeover(self, event_object, *args, **kwargs):
        # ETS2LA detected a manual takeover - let go of the wheel immediately.
        self.relax_wheel()

    def relax_wheel(self):
        if self.backend is None:
            return
        try:
            self.backend.set_force(0.0)
            self.backend.set_autocenter(0.0)
        except Exception:
            pass

    def get_target_steering(self) -> float | None:
        """The steering value ETS2LA wants, normalised to roughly -1..1."""
        steering = self.tags.steering
        steering = self.tags.merge(steering)
        if steering is None:
            return None
        try:
            return float(steering)
        except (TypeError, ValueError):
            return None

    def compute_force(self, target: float, position: float, velocity: float) -> float:
        error = target - position
        if abs(error) < settings.deadzone:
            spring = -position * settings.autocenter
            return self.clamp(spring - velocity * settings.damping)

        # Proportional pull towards the target, minus a damping term that
        # fights fast wheel motion (removes oscillation), plus a gentle
        # spring so the wheel always has some weight.
        force = (
            error * settings.strength
            - velocity * settings.damping
            - position * settings.autocenter * 0.5
        )
        return self.clamp(force)

    def clamp(self, force: float) -> float:
        cap = settings.max_force
        if settings.invert:
            force = -force
        return max(-cap, min(cap, force))

    def run(self):
        # Keep the API warm even when idle so other plugins still get data.
        self.api.run()

        if not self.enabled or self.backend is None or self.backend_name == "none":
            return

        now = time.perf_counter()
        dt = now - self.last_time
        if dt <= 0:
            dt = 1 / 120
        self.last_time = now

        target = self.get_target_steering()
        position = self.backend.get_position()

        if position is None:
            # Backend can not read the wheel (e.g. Logitech state read failed).
            # Still apply auto-center so the wheel does not feel dead.
            if target is not None:
                self.backend.set_force(self.clamp(target * settings.strength))
            return

        velocity = (position - self.last_position) / dt
        self.last_position = position

        # If the driver is actively fighting the wheel, fade the force out so
        # they keep control - this is the "physical takeover" feel.
        fade = 1.0
        if settings.detect_takeover and target is not None:
            fight = abs(velocity)
            if fight > settings.takeover_threshold:
                fade = max(0.0, 1.0 - (fight - settings.takeover_threshold))

        if target is None:
            # No steering command (autosteer off): just give the wheel weight.
            force = self.clamp(
                -position * settings.autocenter - velocity * settings.damping
            )
        else:
            force = self.compute_force(target, position, velocity) * fade

        self.backend.set_force(force)
        self.backend.set_autocenter(settings.autocenter * 0.4)

        # Expose live values for the HUD / debugging.
        self.tags.ffb_target = target
        self.tags.ffb_position = position
        self.tags.ffb_force = force

    def __del__(self):
        try:
            if self.backend is not None:
                self.relax_wheel()
                self.backend.close()
        except Exception:
            pass
