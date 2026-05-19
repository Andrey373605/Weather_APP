from datetime import datetime

from pydantic import BaseModel, Field

from weather_app.domain.enums import TemperatureUnit


class WeatherQueryRequest(BaseModel):
    city: str = Field(..., min_length=1, max_length=255)
    unit: TemperatureUnit = TemperatureUnit.CELSIUS


class WeatherQueryResponse(BaseModel):
    city_name: str
    temperature: float
    unit: TemperatureUnit
    description: str
    served_from_cache: bool
    queried_at: datetime
