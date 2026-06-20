from ETS2LA.UI import (
    ETS2LAPage,
    ETS2LAPageLocation,
    TitleAndDescription,
    SliderWithTitleDescription,
    ComboboxWithTitleDescription,
    CheckboxWithTitleDescription,
    InputWithTitleDescription,
    Text,
    styles,
)
from ETS2LA.Utils.translator import _

from Plugins.ForceFeedback.settings import settings


class SettingsPage(ETS2LAPage):
    title = _("Force Feedback")
    url = "/settings/forcefeedback"
    location = ETS2LAPageLocation.SETTINGS
    refresh_rate = -1

    def set_backend(self, value: str):
        settings.backend = value

    def set_device(self, value: str):
        settings.device = value

    def set_strength(self, value: float):
        settings.strength = value

    def set_autocenter(self, value: float):
        settings.autocenter = value

    def set_damping(self, value: float):
        settings.damping = value

    def set_max_force(self, value: float):
        settings.max_force = value

    def set_deadzone(self, value: float):
        settings.deadzone = value

    def set_invert(self, *args):
        settings.invert = args[0] if args else not settings.invert

    def set_detect_takeover(self, *args):
        settings.detect_takeover = args[0] if args else not settings.detect_takeover

    def set_takeover_threshold(self, value: float):
        settings.takeover_threshold = value

    def render(self):
        TitleAndDescription(
            _("Force Feedback"),
            _(
                "Drives a physical steering wheel (Logitech G29/G27/G920 or any "
                "force-feedback wheel) towards the steering angle calculated by "
                "ETS2LA. The wheel mirrors what the autosteer is doing and you can "
                "feel the road through it."
            ),
        )

        Text(
            _("[Experimental] Requires a force-feedback capable wheel."),
            styles.Classname("font-bold text-muted-foreground"),
        )

        ComboboxWithTitleDescription(
            title=_("Backend"),
            description=_(
                "Which driver to talk to the wheel with. 'auto' picks the first "
                "working one (Logitech SDK on Windows, evdev on Linux)."
            ),
            options=["auto", "logitech", "evdev", "none"],
            default=settings.backend,
            changed=self.set_backend,
        )

        InputWithTitleDescription(
            title=_("Device hint"),
            description=_(
                "Optional. For evdev a path like /dev/input/event5, for the "
                "Logitech SDK the wheel slot index (0-3). Leave empty to "
                "auto-detect."
            ),
            default=settings.device,
            changed=self.set_device,
        )

        SliderWithTitleDescription(
            title=_("Strength"),
            description=_("How hard the wheel is pushed towards the target angle."),
            min=0.0,
            max=1.0,
            step=0.05,
            default=settings.strength,
            changed=self.set_strength,
        )

        SliderWithTitleDescription(
            title=_("Auto-center"),
            description=_(
                "Constant spring force pulling the wheel back to the middle. "
                "Gives the wheel weight even on straight roads."
            ),
            min=0.0,
            max=1.0,
            step=0.05,
            default=settings.autocenter,
            changed=self.set_autocenter,
        )

        SliderWithTitleDescription(
            title=_("Damping"),
            description=_(
                "Resists fast wheel movement to remove oscillation / shaking."
            ),
            min=0.0,
            max=1.0,
            step=0.05,
            default=settings.damping,
            changed=self.set_damping,
        )

        SliderWithTitleDescription(
            title=_("Maximum force"),
            description=_("Hard cap on the force, for comfort and safety."),
            min=0.1,
            max=1.0,
            step=0.05,
            default=settings.max_force,
            changed=self.set_max_force,
        )

        SliderWithTitleDescription(
            title=_("Dead-zone"),
            description=_(
                "Steering error below this value produces no force, which "
                "stops the wheel from buzzing when going straight."
            ),
            min=0.0,
            max=0.1,
            step=0.005,
            default=settings.deadzone,
            changed=self.set_deadzone,
        )

        CheckboxWithTitleDescription(
            title=_("Invert direction"),
            description=_(
                "Flip the force direction if the wheel fights you instead of helping."
            ),
            default=settings.invert,
            changed=self.set_invert,
        )

        CheckboxWithTitleDescription(
            title=_("Soften on takeover"),
            description=_(
                "When you grab and turn the wheel against the autosteer, fade "
                "the force out so you stay in control."
            ),
            default=settings.detect_takeover,
            changed=self.set_detect_takeover,
        )

        SliderWithTitleDescription(
            title=_("Takeover sensitivity"),
            description=_(
                "How much you have to fight the wheel before the force fades out."
            ),
            min=0.1,
            max=1.0,
            step=0.05,
            default=settings.takeover_threshold,
            changed=self.set_takeover_threshold,
        )
