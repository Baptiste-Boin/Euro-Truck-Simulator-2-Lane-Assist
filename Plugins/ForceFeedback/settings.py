from ETS2LA.Settings import ETS2LASettings


class Settings(ETS2LASettings):
    # Which hardware backend to use. "auto" picks the first one that works.
    backend: str = "auto"
    # Optional device hint (evdev path like /dev/input/eventX, or Logitech slot).
    device: str = ""

    # Overall strength of the force pushing the wheel towards the target angle.
    strength: float = 0.6
    # Extra spring force that always pulls the wheel back to center.
    autocenter: float = 0.2
    # Damping reduces oscillation around the target (resists fast wheel motion).
    damping: float = 0.25
    # Maximum force we are ever allowed to send (safety / comfort cap).
    max_force: float = 0.85
    # Below this steering error we apply no force (dead-zone, avoids buzzing).
    deadzone: float = 0.01
    # Invert the force direction if your wheel pushes the wrong way.
    invert: bool = False
    # Soften the force when the user is clearly fighting the wheel (takeover).
    detect_takeover: bool = True
    takeover_threshold: float = 0.35


settings = Settings("forcefeedback")
