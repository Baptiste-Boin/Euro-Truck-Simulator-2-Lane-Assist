from ETS2LA.Settings import ETS2LASettings


class Settings(ETS2LASettings):
    # Only supply a fallback when the game itself has no speed limit. If turned
    # off the plugin still publishes the limit for the HUD but ACC keeps using
    # the static overwrite speed.
    fill_missing_only: bool = True
    # Fallback values for countries that are not in the table (km/h).
    highway_default: float = 80.0
    normal_default: float = 70.0
    announce: bool = False


settings = Settings("countryspeedlimits")
