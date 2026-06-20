from ETS2LA.UI import (
    ETS2LAPage,
    ETS2LAPageLocation,
    TitleAndDescription,
    SliderWithTitleDescription,
    ComboboxWithTitleDescription,
    CheckboxWithTitleDescription,
    Text,
    styles,
)
from ETS2LA.Utils.translator import _

from Plugins.SmartOvertake.settings import settings


class SettingsPage(ETS2LAPage):
    title = _("Smart Overtaking")
    url = "/settings/smartovertake"
    location = ETS2LAPageLocation.SETTINGS
    refresh_rate = -1

    def set_traffic_side(self, value: str):
        settings.traffic_side = value

    def set_min_speed(self, value: float):
        settings.min_speed = value

    def set_slow_margin(self, value: float):
        settings.slow_margin = value

    def set_trigger_distance(self, value: float):
        settings.trigger_distance = value

    def set_gap_ahead(self, value: float):
        settings.gap_ahead = value

    def set_gap_behind(self, value: float):
        settings.gap_behind = value

    def set_intersection_clearance(self, value: float):
        settings.intersection_clearance = value

    def set_announce(self, *args):
        settings.announce = args[0] if args else not settings.announce

    def render(self):
        TitleAndDescription(
            _("Smart Overtaking"),
            _(
                "Watches for slower vehicles ahead and, when the passing lane is "
                "clear, initiates an overtake by signalling - the Map plugin then "
                "performs the lane change. It pulls back in once safely past."
            ),
        )

        Text(
            _("[Experimental] Requires the Map plugin and a multi-lane road."),
            styles.Classname("font-bold text-muted-foreground"),
        )

        ComboboxWithTitleDescription(
            title=_("Traffic side"),
            description=_(
                "Which side you drive on. Decides which side the passing lane is."
            ),
            options=["Right", "Left"],
            default=settings.traffic_side,
            changed=self.set_traffic_side,
        )

        SliderWithTitleDescription(
            title=_("Minimum speed"),
            description=_("Below this speed no overtakes are attempted."),
            suffix="km/h",
            min=20.0,
            max=80.0,
            step=5.0,
            default=settings.min_speed,
            changed=self.set_min_speed,
        )

        SliderWithTitleDescription(
            title=_("Slow margin"),
            description=_(
                "How much slower than your target speed a vehicle must be to be "
                "worth overtaking."
            ),
            suffix="km/h",
            min=2.0,
            max=25.0,
            step=1.0,
            default=settings.slow_margin,
            changed=self.set_slow_margin,
        )

        SliderWithTitleDescription(
            title=_("Trigger distance"),
            description=_(
                "Only start an overtake when the slow vehicle is within this distance."
            ),
            suffix="m",
            min=20.0,
            max=120.0,
            step=5.0,
            default=settings.trigger_distance,
            changed=self.set_trigger_distance,
        )

        SliderWithTitleDescription(
            title=_("Gap ahead"),
            description=_("Required clear space ahead in the passing lane."),
            suffix="m",
            min=10.0,
            max=60.0,
            step=5.0,
            default=settings.gap_ahead,
            changed=self.set_gap_ahead,
        )

        SliderWithTitleDescription(
            title=_("Gap behind"),
            description=_("Required clear space behind in the passing lane."),
            suffix="m",
            min=20.0,
            max=100.0,
            step=5.0,
            default=settings.gap_behind,
            changed=self.set_gap_behind,
        )

        SliderWithTitleDescription(
            title=_("Intersection clearance"),
            description=_("Do not overtake within this distance of a junction."),
            suffix="m",
            min=50.0,
            max=400.0,
            step=10.0,
            default=settings.intersection_clearance,
            changed=self.set_intersection_clearance,
        )

        CheckboxWithTitleDescription(
            title=_("Announce decisions"),
            description=_("Notify when an overtake starts, completes or aborts."),
            default=settings.announce,
            changed=self.set_announce,
        )
