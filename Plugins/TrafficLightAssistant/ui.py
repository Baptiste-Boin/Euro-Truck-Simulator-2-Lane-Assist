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

from Plugins.TrafficLightAssistant.settings import settings


class SettingsPage(ETS2LAPage):
    title = _("Traffic Light Assistant")
    url = "/settings/trafficlightassistant"
    location = ETS2LAPageLocation.SETTINGS
    refresh_rate = -1

    def set_detection_range(self, value: float):
        settings.detection_range = value

    def set_comfort_decel(self, value: float):
        settings.comfort_decel = value

    def set_stop_line_offset(self, value: float):
        settings.stop_line_offset = value

    def set_anticipate(self, *args):
        settings.anticipate_green_end = (
            args[0] if args else not settings.anticipate_green_end
        )

    def set_visualize(self, *args):
        settings.visualize = args[0] if args else not settings.visualize

    def set_announce(self, *args):
        settings.announce = args[0] if args else not settings.announce

    def render(self):
        TitleAndDescription(
            _("Traffic Light Assistant"),
            _(
                "Makes a clear stop-or-go decision at traffic lights, including "
                "the tricky amber 'dilemma zone': it stops if it can do so "
                "comfortably, and clears the junction if it is already too close "
                "to stop safely."
            ),
        )

        Text(
            _("[Experimental] Complements Adaptive Cruise Control."),
            styles.Classname("font-bold text-muted-foreground"),
        )

        SliderWithTitleDescription(
            title=_("Detection range"),
            description=_("How far ahead traffic lights are reacted to."),
            suffix="m",
            min=40.0,
            max=200.0,
            step=10.0,
            default=settings.detection_range,
            changed=self.set_detection_range,
        )

        SliderWithTitleDescription(
            title=_("Comfortable braking"),
            description=_(
                "The deceleration used to decide whether the truck can still "
                "stop in time. Lower = more cautious (stops earlier)."
            ),
            suffix="m/s²",
            min=1.0,
            max=4.0,
            step=0.1,
            default=settings.comfort_decel,
            changed=self.set_comfort_decel,
        )

        SliderWithTitleDescription(
            title=_("Stop line offset"),
            description=_("How far before the light the truck stops."),
            suffix="m",
            min=2.0,
            max=14.0,
            step=0.5,
            default=settings.stop_line_offset,
            changed=self.set_stop_line_offset,
        )

        CheckboxWithTitleDescription(
            title=_("Anticipate green ending"),
            description=_(
                "Start slowing for a green light that is about to turn amber."
            ),
            default=settings.anticipate_green_end,
            changed=self.set_anticipate,
        )

        CheckboxWithTitleDescription(
            title=_("Visualize"),
            description=_("Draw the targeted light and the stop decision in AR."),
            default=settings.visualize,
            changed=self.set_visualize,
        )

        CheckboxWithTitleDescription(
            title=_("Announce decisions"),
            description=_("Notify on stop / go / amber-clear decisions."),
            default=settings.announce,
            changed=self.set_announce,
        )
