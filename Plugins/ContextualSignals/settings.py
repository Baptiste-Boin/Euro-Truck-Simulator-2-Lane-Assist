from ETS2LA.Settings import ETS2LASettings


class Settings(ETS2LASettings):
    # Honk when ETS2LA performs an emergency brake (AEB).
    warning_honk: bool = True
    use_air_horn: bool = False  # use the loud air horn instead of the city horn

    # Flash the headlights to say "thank you" after completing an overtake.
    thank_flash: bool = True

    # Automatically switch between high and low beams at night.
    auto_high_beam: bool = True
    night_start_hour: int = 20
    night_end_hour: int = 6
    # Dip the high beams if a vehicle is within this distance ahead / oncoming.
    high_beam_dip_range: float = 140.0

    # Cooldown between any two signal actions (seconds).
    cooldown: float = 2.0
    announce: bool = False


settings = Settings("contextualsignals")
