from ETS2LA.UI import (
    ETS2LAPage,
    ETS2LAPageLocation,
    TitleAndDescription,
    SliderWithTitleDescription,
    CheckboxWithTitleDescription,
)
from ETS2LA.Utils.translator import _

from Plugins.ContextualSignals.settings import settings


class SettingsPage(ETS2LAPage):
    title = _("Contextual Signals")
    url = "/settings/contextualsignals"
    location = ETS2LAPageLocation.SETTINGS
    refresh_rate = -1

    def set_warning_honk(self, *args):
        settings.warning_honk = args[0] if args else not settings.warning_honk

    def set_air_horn(self, *args):
        settings.use_air_horn = args[0] if args else not settings.use_air_horn

    def set_thank_flash(self, *args):
        settings.thank_flash = args[0] if args else not settings.thank_flash

    def set_auto_high_beam(self, *args):
        settings.auto_high_beam = args[0] if args else not settings.auto_high_beam

    def set_dip_range(self, value: float):
        settings.high_beam_dip_range = value

    def render(self):
        TitleAndDescription(
            _("Contextual Signals"),
            _(
                "Uses the horn and headlights like a real driver would: a warning "
                "honk during emergency braking, a thank-you flash after an "
                "overtake, and automatic high beams on empty night roads."
            ),
        )

        CheckboxWithTitleDescription(
            title=_("Warning honk"),
            description=_("Honk the horn when ETS2LA has to brake hard (AEB)."),
            default=settings.warning_honk,
            changed=self.set_warning_honk,
        )

        CheckboxWithTitleDescription(
            title=_("Use air horn"),
            description=_("Use the loud air horn instead of the city horn."),
            default=settings.use_air_horn,
            changed=self.set_air_horn,
        )

        CheckboxWithTitleDescription(
            title=_("Thank-you flash"),
            description=_("Flash the headlights after completing an overtake."),
            default=settings.thank_flash,
            changed=self.set_thank_flash,
        )

        CheckboxWithTitleDescription(
            title=_("Automatic high beams"),
            description=_(
                "Switch to high beams on empty roads at night, dipping them when "
                "another vehicle is near."
            ),
            default=settings.auto_high_beam,
            changed=self.set_auto_high_beam,
        )

        SliderWithTitleDescription(
            title=_("High beam dip range"),
            description=_("Dip the high beams when a vehicle is within this distance."),
            suffix="m",
            min=50.0,
            max=250.0,
            step=10.0,
            default=settings.high_beam_dip_range,
            changed=self.set_dip_range,
        )
