from ETS2LA.Settings import ETS2LASettings


class Settings(ETS2LASettings):
    # Start watching an intersection / roundabout this many meters before it.
    approach_distance: float = 45.0
    # How far ahead (seconds) we project other vehicles to see if they'll be in
    # the junction when we arrive.
    lookahead_time: float = 3.0
    # Extra margin around the junction bounding box when testing for vehicles.
    box_offset: float = 6.0
    # Stop this many meters before the give-way line when yielding.
    stop_margin: float = 4.0
    # Ignore vehicles slower than this (m/s) - parked / barely moving.
    min_vehicle_speed: float = 0.8
    # Only yield to vehicles within this radius of the junction.
    yield_radius: float = 70.0
    # Draw the conflict zone and yielded vehicles in AR.
    visualize: bool = True
    announce: bool = True


settings = Settings("roundabouts")
