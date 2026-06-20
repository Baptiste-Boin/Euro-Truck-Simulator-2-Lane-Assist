"""Default truck speed limits (km/h) per country and road type.

These are used as a fallback only when the game does not report a speed limit
(no sign has been detected yet). Values are the typical legal limits for heavy
goods vehicles, split into "highway" (motorway / autobahn) and "normal"
(everything else - rural and urban roads).

Country tokens match the ``closest_country`` tag published by the Map plugin
(lower-cased). Unknown countries fall back to ``DEFAULT``.
"""

# {country_token: {"highway": km/h, "normal": km/h}}
TRUCK_LIMITS = {
    # --- Euro Truck Simulator 2 (Europe) ---
    "austria": {"highway": 80, "normal": 70},
    "belgium": {"highway": 90, "normal": 70},
    "bulgaria": {"highway": 100, "normal": 80},
    "croatia": {"highway": 90, "normal": 80},
    "czech": {"highway": 80, "normal": 80},
    "denmark": {"highway": 80, "normal": 70},
    "estonia": {"highway": 90, "normal": 70},
    "finland": {"highway": 80, "normal": 80},
    "france": {"highway": 90, "normal": 80},
    "germany": {"highway": 80, "normal": 60},
    "greece": {"highway": 90, "normal": 80},
    "hungary": {"highway": 80, "normal": 70},
    "italy": {"highway": 80, "normal": 70},
    "latvia": {"highway": 80, "normal": 80},
    "lithuania": {"highway": 90, "normal": 70},
    "luxembourg": {"highway": 90, "normal": 75},
    "netherlands": {"highway": 80, "normal": 70},
    "norway": {"highway": 80, "normal": 80},
    "poland": {"highway": 80, "normal": 70},
    "portugal": {"highway": 90, "normal": 80},
    "romania": {"highway": 90, "normal": 80},
    "slovakia": {"highway": 90, "normal": 80},
    "slovenia": {"highway": 80, "normal": 80},
    "spain": {"highway": 90, "normal": 80},
    "sweden": {"highway": 90, "normal": 80},
    "switzerland": {"highway": 80, "normal": 80},
    "uk": {"highway": 96, "normal": 80},  # 60 mph / 50 mph
    "unitedkingdom": {"highway": 96, "normal": 80},
    "turkey": {"highway": 90, "normal": 80},
    "russia": {"highway": 90, "normal": 70},
}

# --- American Truck Simulator (US states, converted from mph) ---
# Many states share limits; only notable ones are listed, the rest use DEFAULT.
ATS_LIMITS = {
    "california": {"highway": 88, "normal": 88},  # 55 mph trucks
    "texas": {"highway": 121, "normal": 105},  # 75 / 65 mph
    "nevada": {"highway": 112, "normal": 105},
    "arizona": {"highway": 121, "normal": 105},
    "oregon": {"highway": 105, "normal": 88},
    "washington": {"highway": 96, "normal": 88},
    "newmexico": {"highway": 121, "normal": 105},
    "utah": {"highway": 129, "normal": 105},
    "colorado": {"highway": 121, "normal": 105},
    "montana": {"highway": 113, "normal": 113},
    "wyoming": {"highway": 129, "normal": 105},
    "idaho": {"highway": 113, "normal": 105},
    "kansas": {"highway": 121, "normal": 105},
    "oklahoma": {"highway": 121, "normal": 105},
    "nebraska": {"highway": 121, "normal": 105},
}

TRUCK_LIMITS.update(ATS_LIMITS)

DEFAULT = {"highway": 80, "normal": 70}


def lookup(
    country: str | None,
    road_type: str | None,
    highway_default: float,
    normal_default: float,
) -> float:
    """Return the fallback limit (km/h) for a country / road type."""
    key = "highway" if road_type == "highway" else "normal"

    table = DEFAULT
    if country:
        table = TRUCK_LIMITS.get(country.strip().lower().replace(" ", ""), None)
        if table is None:
            table = {"highway": highway_default, "normal": normal_default}

    return float(table.get(key, normal_default if key == "normal" else highway_default))
