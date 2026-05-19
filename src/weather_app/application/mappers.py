from datetime import UTC, datetime

from weather_app.application.dtos import (
    ExportHistoryInputDTO,
    HistoryItemDTO,
    ListHistoryInputDTO,
    ListHistoryOutputDTO,
    QueryWeatherOutputDTO,
)
from weather_app.application.history_query import HistoryFilters, Pagination
from weather_app.domain.entities import WeatherQueryLog
from weather_app.application.weather_read_model import WeatherSnapshot
from weather_app.domain.enums import TemperatureUnit


def celsius_to_fahrenheit(celsius: float) -> float:
    return celsius * 9 / 5 + 32


def convert_temperature(celsius: float, unit: TemperatureUnit) -> float:
    if unit == TemperatureUnit.FAHRENHEIT:
        return round(celsius_to_fahrenheit(celsius), 2)
    return round(celsius, 2)


def build_cache_key(city_query: str) -> str:
    return city_query.strip().casefold()


def snapshot_to_query_log(
    snapshot: WeatherSnapshot,
    unit: TemperatureUnit,
    served_from_cache: bool,
    client_ip: str,
) -> WeatherQueryLog:
    return WeatherQueryLog(
        city_name=snapshot.city_name,
        temperature_c=snapshot.temperature_c,
        weather_description=snapshot.description,
        unit=unit,
        served_from_cache=served_from_cache,
        client_ip=client_ip,
    )


def snapshot_to_output_dto(
    snapshot: WeatherSnapshot,
    unit: TemperatureUnit,
    served_from_cache: bool,
) -> QueryWeatherOutputDTO:
    return QueryWeatherOutputDTO(
        city_name=snapshot.city_name,
        temperature=convert_temperature(snapshot.temperature_c, unit),
        unit=unit,
        description=snapshot.description,
        served_from_cache=served_from_cache,
        queried_at=datetime.now(UTC),
    )


def log_to_history_item_dto(log: WeatherQueryLog) -> HistoryItemDTO:
    assert log.id is not None
    assert log.created_at is not None
    return HistoryItemDTO(
        id=log.id,
        city_name=log.city_name,
        temperature=convert_temperature(log.temperature_c, log.unit),
        weather_description=log.weather_description,
        unit=log.unit,
        served_from_cache=log.served_from_cache,
        client_ip=log.client_ip,
        created_at=log.created_at,
    )


def list_input_to_filters(dto: ListHistoryInputDTO) -> HistoryFilters:
    return HistoryFilters(
        city_name=dto.city_name,
        date_from=dto.date_from,
        date_to=dto.date_to,
    )


def list_input_to_pagination(dto: ListHistoryInputDTO) -> Pagination:
    return Pagination(page=dto.page, page_size=dto.page_size)


def logs_to_list_output(
    logs: list[WeatherQueryLog],
    total: int,
    pagination: Pagination,
) -> ListHistoryOutputDTO:
    return ListHistoryOutputDTO(
        items=[log_to_history_item_dto(log) for log in logs],
        total=total,
        page=pagination.page,
        page_size=pagination.page_size,
    )


def export_input_to_filters(dto: ExportHistoryInputDTO) -> HistoryFilters:
    return HistoryFilters(
        city_name=dto.city_name,
        date_from=dto.date_from,
        date_to=dto.date_to,
    )
