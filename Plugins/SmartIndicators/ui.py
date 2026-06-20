from ETS2LA.UI import (
    ETS2LAPage,
    ETS2LAPageLocation,
    TitleAndDescription,
    SliderWithTitleDescription,
    CheckboxWithTitleDescription,
)
from ETS2LA.Utils.translator import _

from Plugins.SmartIndicators.settings import settings


class SettingsPage(ETS2LAPage):
    title = _("Smart Indicators")
    url = "/settings/smartindicators"
    location = ETS2LAPageLocation.SETTINGS
    refresh_rate = -1

    def set_lead_time(self, value: float):
        settings.lead_time = value

    def set_turn_threshold(self, value: float):
        settings.turn_threshold = value

    def set_max_turn_speed(self, value: float):
        settings.max_turn_speed = value

    def set_manage_lane_changes(self, *args):
        settings.manage_lane_changes = (
            args[0] if args else not settings.manage_lane_changes
        )

    def set_announce(self, *args):
        settings.announce = args[0] if args else not settings.announce

    def render(self):
        TitleAndDescription(
            _("Smart Indicators"),
            _(
                "Automatically switches the turn signals on a few seconds before "
                "a turn or lane change and switches them off once the maneuver is "
                "finished - just like a real driver would."
            ),
        )

        SliderWithTitleDescription(
            title=_("Lead time"),
            description=_(
                "How many seconds before the turn the indicator switches on."
            ),
            suffix=_("s"),
            min=1.0,
            max=8.0,
            step=0.5,
            default=settings.lead_time,
            changed=self.set_lead_time,
        )

        SliderWithTitleDescription(
            title=_("Turn threshold"),
            description=_(
                "How sharp the road has to bend before it counts as a turn worth "
                "indicating."
            ),
            suffix="°",
            min=5.0,
            max=45.0,
            step=1.0,
            default=settings.turn_threshold,
            changed=self.set_turn_threshold,
        )

        SliderWithTitleDescription(
            title=_("Max turn speed"),
            description=_(
                "Above this speed gentle curves are ignored (no indicating on "
                "fast highway bends)."
            ),
            suffix="km/h",
            min=30.0,
            max=110.0,
            step=5.0,
            default=settings.max_turn_speed,
            changed=self.set_max_turn_speed,
        )

        CheckboxWithTitleDescription(
            title=_("Pre-signal lane changes"),
            description=_(
                "Switch the blinker on a few seconds before a lane change starts, "
                "in addition to the Map plugin's own signalling."
            ),
            default=settings.manage_lane_changes,
            changed=self.set_manage_lane_changes,
        )

        CheckboxWithTitleDescription(
            title=_("Announce decisions"),
            description=_("Show a notification whenever an indicator is set."),
            default=settings.announce,
            changed=self.set_announce,
        )
