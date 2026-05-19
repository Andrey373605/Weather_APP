from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from weather_app.domain.enums import TemperatureUnit


class HistoryItemResponse(BaseModel):
    id: UUID
    city_name: str
    temperature: float
    weather_description: str
    unit: TemperatureUnit
    served_from_cache: bool
    client_ip: str
    created_at: datetime


class HistoryListResponse(BaseModel):
    items: list[HistoryItemResponse]
    total: int
    page: int
    page_size: int


class ErrorResponse(BaseModel):
    error: str
    message: str
