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

from Plugins.AutoParking.settings import settings


class SettingsPage(ETS2LAPage):
    title = _("Auto Parking")
    url = "/settings/autoparking"
    location = ETS2LAPageLocation.SETTINGS
    refresh_rate = -1

    def set_approach_distance(self, value: float):
        settings.approach_distance = value

    def set_park_distance(self, value: float):
        settings.park_distance = value

    def set_stop_offset(self, value: float):
        settings.stop_offset = value

    def set_engage_parking_brake(self, *args):
        settings.engage_parking_brake = (
            args[0] if args else not settings.engage_parking_brake
        )

    def set_hazards(self, *args):
        settings.hazards_when_parked = (
            args[0] if args else not settings.hazards_when_parked
        )

    def set_announce(self, *args):
        settings.announce = args[0] if args else not settings.announce

    def render(self):
        TitleAndDescription(
            _("Auto Parking"),
            _(
                "Brings the truck to a smooth, controlled stop at the destination "
                "when arriving at a company, then secures it with the parking "
                "brake and hazard lights."
            ),
        )

        Text(
            _("[Experimental] Uses the in-game GPS route distance."),
            styles.Classname("font-bold text-muted-foreground"),
        )

        SliderWithTitleDescription(
            title=_("Approach distance"),
            description=_("How far from the destination the arrival sequence begins."),
            suffix="m",
            min=30.0,
            max=200.0,
            step=10.0,
            default=settings.approach_distance,
            changed=self.set_approach_distance,
        )

        SliderWithTitleDescription(
            title=_("Park distance"),
            description=_("Distance from the destination at which we fully stop."),
            suffix="m",
            min=4.0,
            max=40.0,
            step=1.0,
            default=settings.park_distance,
            changed=self.set_park_distance,
        )

        SliderWithTitleDescription(
            title=_("Stop offset"),
            description=_("Stop this far short of the exact destination point."),
            suffix="m",
            min=0.0,
            max=8.0,
            step=0.5,
            default=settings.stop_offset,
            changed=self.set_stop_offset,
        )

        CheckboxWithTitleDescription(
            title=_("Engage parking brake"),
            description=_("Apply the parking brake once stopped at the destination."),
            default=settings.engage_parking_brake,
            changed=self.set_engage_parking_brake,
        )

        CheckboxWithTitleDescription(
            title=_("Hazards when parked"),
            description=_("Switch on the hazard lights while parked."),
            default=settings.hazards_when_parked,
            changed=self.set_hazards,
        )

        CheckboxWithTitleDescription(
            title=_("Announce decisions"),
            description=_("Notify on arrival and when parked."),
            default=settings.announce,
            changed=self.set_announce,
        )
