from weather_app.application.dtos import (
    ExportHistoryInputDTO,
    ListHistoryInputDTO,
    ListHistoryOutputDTO,
    QueryWeatherInputDTO,
    QueryWeatherOutputDTO,
)
from weather_app.presentation.schemas.history import HistoryItemResponse, HistoryListResponse
from weather_app.presentation.schemas.weather import WeatherQueryRequest, WeatherQueryResponse


def request_to_query_input(
    body: WeatherQueryRequest,
    client_ip: str,
) -> QueryWeatherInputDTO:
    return QueryWeatherInputDTO(
        city_query=body.city,
        unit=body.unit,
        client_ip=client_ip,
    )


def output_to_weather_response(dto: QueryWeatherOutputDTO) -> WeatherQueryResponse:
    return WeatherQueryResponse(
        city_name=dto.city_name,
        temperature=dto.temperature,
        unit=dto.unit,
        description=dto.description,
        served_from_cache=dto.served_from_cache,
        queried_at=dto.queried_at,
    )


def query_params_to_list_input(
    city: str | None,
    date_from,
    date_to,
    page: int,
    page_size: int,
) -> ListHistoryInputDTO:
    return ListHistoryInputDTO(
        city_name=city,
        date_from=date_from,
        date_to=date_to,
        page=page,
        page_size=page_size,
    )


def list_output_to_response(dto: ListHistoryOutputDTO) -> HistoryListResponse:
    return HistoryListResponse(
        items=[
            HistoryItemResponse(
                id=item.id,
                city_name=item.city_name,
                temperature=item.temperature,
                weather_description=item.weather_description,
                unit=item.unit,
                served_from_cache=item.served_from_cache,
                client_ip=item.client_ip,
                created_at=item.created_at,
            )
            for item in dto.items
        ],
        total=dto.total,
        page=dto.page,
        page_size=dto.page_size,
    )


def query_params_to_export_input(
    city: str | None,
    date_from,
    date_to,
) -> ExportHistoryInputDTO:
    return ExportHistoryInputDTO(
        city_name=city,
        date_from=date_from,
        date_to=date_to,
    )
