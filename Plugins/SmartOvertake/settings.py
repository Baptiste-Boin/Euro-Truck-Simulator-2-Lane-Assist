from ETS2LA.Settings import ETS2LASettings


class Settings(ETS2LASettings):
    # Traffic side - decides which side the passing lane is on.
    # "Right" = drive on the right, overtake on the left (continental Europe).
    traffic_side: str = "Right"

    # Don't overtake below this speed (km/h).
    min_speed: float = 45.0
    # A vehicle in front counts as "slow" if it is at least this much slower
    # than our target speed (km/h).
    slow_margin: float = 8.0
    # Only start an overtake if the vehicle in front is within this distance (m).
    trigger_distance: float = 60.0

    # Passing lane gap requirements (meters).
    gap_ahead: float = 25.0
    gap_behind: float = 45.0
    # Lateral band that defines the passing lane (meters from truck center line).
    lane_min: float = 2.2
    lane_max: float = 7.5

    # An approaching vehicle in the passing lane closing faster than this is
    # treated as unsafe (m/s of closing speed).
    max_closing_speed: float = 4.0

    # Don't overtake within this distance of the next intersection (m).
    intersection_clearance: float = 160.0
    # How far behind the overtaken vehicle must be before we pull back in (m).
    return_clearance: float = 18.0
    # Abort an overtake that has not progressed after this long (seconds).
    abort_timeout: float = 12.0

    announce: bool = True


settings = Settings("smartovertake")
