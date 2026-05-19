from weather_app.application.dtos import ListHistoryInputDTO, ListHistoryOutputDTO
from weather_app.application.mappers import (
    list_input_to_filters,
    list_input_to_pagination,
    logs_to_list_output,
)
from weather_app.application.interfaces.weather_query_repository import WeatherQueryRepository


class ListWeatherHistoryUseCase:
    def __init__(self, repository: WeatherQueryRepository) -> None:
        self._repository = repository

    async def execute(self, dto: ListHistoryInputDTO) -> ListHistoryOutputDTO:
        filters = list_input_to_filters(dto)
        pagination = list_input_to_pagination(dto)
        logs, total = await self._repository.list_filtered(filters, pagination)
        return logs_to_list_output(logs, total, pagination)
