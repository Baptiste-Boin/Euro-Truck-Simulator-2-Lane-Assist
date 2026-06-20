from ETS2LA.UI import (
    ETS2LAPage,
    ETS2LAPageLocation,
    TitleAndDescription,
    SliderWithTitleDescription,
    CheckboxWithTitleDescription,
    Text,
    styles,
)
from ETS2LA.Utils.translator import _

from Plugins.CountrySpeedLimits.settings import settings


class SettingsPage(ETS2LAPage):
    title = _("Country Speed Limits")
    url = "/settings/countryspeedlimits"
    location = ETS2LAPageLocation.SETTINGS
    refresh_rate = -1

    def set_fill_missing_only(self, *args):
        settings.fill_missing_only = args[0] if args else not settings.fill_missing_only

    def set_highway_default(self, value: float):
        settings.highway_default = value

    def set_normal_default(self, value: float):
        settings.normal_default = value

    def set_announce(self, *args):
        settings.announce = args[0] if args else not settings.announce

    def render(self):
        TitleAndDescription(
            _("Country Speed Limits"),
            _(
                "Provides a sensible truck speed limit based on the current "
                "country and road type when the game has not detected a speed "
                "sign yet. Adaptive Cruise Control picks this up automatically."
            ),
        )

        Text(
            _("[Experimental] Works together with Adaptive Cruise Control."),
            styles.Classname("font-bold text-muted-foreground"),
        )

        CheckboxWithTitleDescription(
            title=_("Only fill missing limits"),
            description=_(
                "When enabled the country limit is only used if the game has no "
                "speed limit of its own. The game's own signs always win."
            ),
            default=settings.fill_missing_only,
            changed=self.set_fill_missing_only,
        )

        SliderWithTitleDescription(
            title=_("Highway default"),
            description=_("Fallback motorway limit for countries not in the table."),
            suffix="km/h",
            min=60.0,
            max=130.0,
            step=5.0,
            default=settings.highway_default,
            changed=self.set_highway_default,
        )

        SliderWithTitleDescription(
            title=_("Normal road default"),
            description=_(
                "Fallback limit for rural / urban roads for countries not in the table."
            ),
            suffix="km/h",
            min=40.0,
            max=110.0,
            step=5.0,
            default=settings.normal_default,
            changed=self.set_normal_default,
        )

        CheckboxWithTitleDescription(
            title=_("Announce changes"),
            description=_("Notify when the assumed country speed limit changes."),
            default=settings.announce,
            changed=self.set_announce,
        )
