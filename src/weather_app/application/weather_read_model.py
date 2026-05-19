from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class Coordinates:
    lat: float
    lon: float


@dataclass(frozen=True, slots=True)
class WeatherSnapshot:
    city_name: str
    coordinates: Coordinates
    temperature_c: float
    description: str
    cached_at: datetime | None = None
