from ETS2LA.Controls import ControlEvent
from ETS2LA.Utils.translator import _

toggle_ffb = ControlEvent(
    "toggle_ffb",
    _("Toggle Force Feedback"),
    "button",
    description=_("Enable or disable the physical wheel force feedback."),
    default="j",
)
