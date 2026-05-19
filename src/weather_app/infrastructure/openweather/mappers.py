from weather_app.application.weather_read_model import Coordinates, WeatherSnapshot
from weather_app.domain.exceptions import CityNotFoundException


def build_canonical_city_name(location: dict) -> str:
    name = location["name"]
    country = location.get("country", "")
    state = location.get("state")
    if state and country == "US":
        return f"{name}, {state}, {country}"
    return f"{name}, {country}"


def geocode_response_to_city(geocode_results: list[dict], city_query: str) -> tuple[str, Coordinates]:
    if not geocode_results:
        raise CityNotFoundException(city_query)
    location = geocode_results[0]
    canonical_name = build_canonical_city_name(location)
    coordinates = Coordinates(lat=location["lat"], lon=location["lon"])
    return canonical_name, coordinates


def current_weather_response_to_snapshot(
    payload: dict,
    city_name: str,
    coordinates: Coordinates,
) -> WeatherSnapshot:
    weather = payload["weather"][0]
    return WeatherSnapshot(
        city_name=city_name,
        coordinates=coordinates,
        temperature_c=float(payload["main"]["temp"]),
        description=weather["description"],
    )
