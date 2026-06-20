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

from Plugins.Roundabouts.settings import settings


class SettingsPage(ETS2LAPage):
    title = _("Roundabouts & Junctions")
    url = "/settings/roundabouts"
    location = ETS2LAPageLocation.SETTINGS
    refresh_rate = -1

    def set_approach_distance(self, value: float):
        settings.approach_distance = value

    def set_lookahead_time(self, value: float):
        settings.lookahead_time = value

    def set_yield_radius(self, value: float):
        settings.yield_radius = value

    def set_stop_margin(self, value: float):
        settings.stop_margin = value

    def set_visualize(self, *args):
        settings.visualize = args[0] if args else not settings.visualize

    def set_announce(self, *args):
        settings.announce = args[0] if args else not settings.announce

    def render(self):
        TitleAndDescription(
            _("Roundabouts & Junctions"),
            _(
                "Watches the next roundabout or intersection and yields to "
                "traffic that already has priority, stopping at the give-way "
                "line until the way is clear."
            ),
        )

        Text(
            _("[Experimental]"),
            styles.Classname("font-bold text-muted-foreground"),
        )

        SliderWithTitleDescription(
            title=_("Approach distance"),
            description=_(
                "How far before a junction the assistant starts looking for "
                "priority traffic."
            ),
            suffix="m",
            min=15.0,
            max=100.0,
            step=5.0,
            default=settings.approach_distance,
            changed=self.set_approach_distance,
        )

        SliderWithTitleDescription(
            title=_("Lookahead time"),
            description=_(
                "How far ahead other vehicles are projected to decide if they "
                "will be in the junction when you arrive."
            ),
            suffix=_("s"),
            min=1.0,
            max=6.0,
            step=0.5,
            default=settings.lookahead_time,
            changed=self.set_lookahead_time,
        )

        SliderWithTitleDescription(
            title=_("Yield radius"),
            description=_(
                "Only vehicles within this radius of the junction are "
                "considered for yielding."
            ),
            suffix="m",
            min=30.0,
            max=120.0,
            step=5.0,
            default=settings.yield_radius,
            changed=self.set_yield_radius,
        )

        SliderWithTitleDescription(
            title=_("Stop margin"),
            description=_("How far before the give-way line the truck stops."),
            suffix="m",
            min=1.0,
            max=12.0,
            step=0.5,
            default=settings.stop_margin,
            changed=self.set_stop_margin,
        )

        CheckboxWithTitleDescription(
            title=_("Visualize"),
            description=_("Draw the conflict zone and yielded vehicles in AR."),
            default=settings.visualize,
            changed=self.set_visualize,
        )

        CheckboxWithTitleDescription(
            title=_("Announce decisions"),
            description=_("Notify when the truck yields or proceeds."),
            default=settings.announce,
            changed=self.set_announce,
        )
