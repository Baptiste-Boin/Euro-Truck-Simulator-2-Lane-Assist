from ETS2LA.Settings import ETS2LASettings


class Settings(ETS2LASettings):
    # Distance at which we start reacting to a traffic light (meters).
    detection_range: float = 110.0
    # Comfortable deceleration used to decide if we can still stop (m/s^2).
    comfort_decel: float = 2.5
    # Driver reaction time added to the stopping distance (seconds).
    reaction_time: float = 0.8
    # Stop this many meters before the light / stop line.
    stop_line_offset: float = 6.0
    # Treat a green light that is about to change as a yellow (anticipation).
    anticipate_green_end: bool = True
    green_end_threshold: float = 2.0  # seconds of green left
    visualize: bool = True
    announce: bool = True


settings = Settings("trafficlightassistant")
