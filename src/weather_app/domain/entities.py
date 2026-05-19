from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from weather_app.domain.enums import TemperatureUnit


@dataclass(slots=True)
class WeatherQueryLog:
    city_name: str
    temperature_c: float
    weather_description: str
    unit: TemperatureUnit
    served_from_cache: bool
    client_ip: str
    id: UUID | None = None
    created_at: datetime | None = None
