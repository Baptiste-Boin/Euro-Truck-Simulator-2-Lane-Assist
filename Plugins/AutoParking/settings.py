from ETS2LA.Settings import ETS2LASettings


class Settings(ETS2LASettings):
    # Start the arrival sequence when the GPS route distance drops below this (m).
    approach_distance: float = 90.0
    # Begin the final stop when within this distance of the destination (m).
    park_distance: float = 14.0
    # Stop this many meters short of the exact destination point.
    stop_offset: float = 2.0
    # Speed below which we consider the truck stopped (km/h).
    stopped_speed: float = 1.5
    # Secure the truck once stopped (engage the parking brake).
    engage_parking_brake: bool = True
    # Turn on hazard lights while parked.
    hazards_when_parked: bool = True
    announce: bool = True


settings = Settings("autoparking")
