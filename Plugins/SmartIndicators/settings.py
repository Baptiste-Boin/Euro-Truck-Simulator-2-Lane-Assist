from ETS2LA.Settings import ETS2LASettings


class Settings(ETS2LASettings):
    # How many seconds before the maneuver the blinker should switch on.
    lead_time: float = 3.0
    # Minimum heading change (degrees) for a prefab route to count as a turn.
    turn_threshold: float = 18.0
    # Don't bother signalling for turns taken faster than this (km/h) - usually
    # gentle highway curves where indicating looks wrong.
    max_turn_speed: float = 70.0
    # Also pre-signal lane changes a few seconds early (complements the Map
    # plugin, which only signals once the lane change actually starts).
    manage_lane_changes: bool = True
    # Cooldown between blinker key presses so we don't double-toggle.
    press_cooldown: float = 0.4
    # Flip left/right if the turn detection comes out mirrored on your setup.
    invert_direction: bool = False
    # Announce decisions in the notification feed.
    announce: bool = False


settings = Settings("smartindicators")
