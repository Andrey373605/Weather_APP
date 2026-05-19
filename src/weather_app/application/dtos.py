from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from weather_app.domain.enums import TemperatureUnit


@dataclass(frozen=True, slots=True)
class QueryWeatherInputDTO:
    city_query: str
    unit: TemperatureUnit
    client_ip: str


@dataclass(frozen=True, slots=True)
class QueryWeatherOutputDTO:
    city_name: str
    temperature: float
    unit: TemperatureUnit
    description: str
    served_from_cache: bool
    queried_at: datetime


@dataclass(frozen=True, slots=True)
class ListHistoryInputDTO:
    city_name: str | None
    date_from: datetime | None
    date_to: datetime | None
    page: int
    page_size: int


@dataclass(frozen=True, slots=True)
class HistoryItemDTO:
    id: UUID
    city_name: str
    temperature: float
    weather_description: str
    unit: TemperatureUnit
    served_from_cache: bool
    client_ip: str
    created_at: datetime


@dataclass(frozen=True, slots=True)
class ListHistoryOutputDTO:
    items: list[HistoryItemDTO]
    total: int
    page: int
    page_size: int


@dataclass(frozen=True, slots=True)
class ExportHistoryInputDTO:
    city_name: str | None
    date_from: datetime | None
    date_to: datetime | None
