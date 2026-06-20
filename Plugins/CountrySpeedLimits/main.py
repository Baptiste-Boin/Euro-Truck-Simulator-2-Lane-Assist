from ETS2LA.Plugin import Author, ETS2LAPlugin, PluginDescription
from ETS2LA.Utils.translator import _

from Plugins.CountrySpeedLimits import limits
from Plugins.CountrySpeedLimits.settings import settings
from Plugins.CountrySpeedLimits.ui import SettingsPage


class Plugin(ETS2LAPlugin):
    description = PluginDescription(
        name=_("Country Speed Limits"),
        version="1.0",
        description=_(
            "Supplies a country and road-type aware truck speed limit to "
            "Adaptive Cruise Control when the game has not detected a sign."
        ),
        modules=["TruckSimAPI"],
        tags=["Base", "Speed Control"],
        fps_cap=5,
    )

    author = Author(
        name="Baptiste-Boin",
        url="https://github.com/Baptiste-Boin",
        icon="https://avatars.githubusercontent.com/u/0?v=4",
    )

    pages = [SettingsPage]

    last_announced = None

    def init(self):
        self.api = self.modules.TruckSimAPI

    def run(self):
        api = self.api.run()
        if not api or "truckFloat" not in api:
            return

        country = self.tags.merge(self.tags.closest_country)
        road_type = self.tags.merge(self.tags.road_type)

        limit = limits.lookup(
            country,
            road_type,
            settings.highway_default,
            settings.normal_default,
        )

        # Publish for the HUD / other plugins regardless of the ACC hand-off.
        self.tags.country_speed_limit = limit

        game_limit = api["truckFloat"].get("speedLimit", -1)
        if settings.fill_missing_only and game_limit is not None and game_limit >= 0:
            # The game knows the limit - don't override it, just clear our hint.
            self.tags.external_speed_limit = 0
        else:
            self.tags.external_speed_limit = limit

        if settings.announce and country and self.last_announced != (country, limit):
            self.notify(
                _("{country}: assuming a {limit:.0f} km/h truck limit.").format(
                    country=str(country), limit=limit
                )
            )
            self.last_announced = (country, limit)
