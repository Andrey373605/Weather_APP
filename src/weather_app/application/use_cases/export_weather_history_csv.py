import csv
import io
from collections.abc import AsyncIterator

from weather_app.application.dtos import ExportHistoryInputDTO
from weather_app.application.mappers import convert_temperature, export_input_to_filters
from weather_app.application.interfaces.weather_query_repository import WeatherQueryRepository


class ExportWeatherHistoryCsvUseCase:
    HEADER = [
        "id",
        "city_name",
        "temperature",
        "weather_description",
        "unit",
        "served_from_cache",
        "client_ip",
        "created_at",
    ]

    def __init__(
        self,
        repository: WeatherQueryRepository,
        chunk_size: int = 100,
    ) -> None:
        self._repository = repository
        self._chunk_size = chunk_size

    async def execute(self, dto: ExportHistoryInputDTO) -> AsyncIterator[str]:
        buffer = io.StringIO()
        writer = csv.writer(buffer)
        writer.writerow(self.HEADER)
        yield buffer.getvalue()

        filters = export_input_to_filters(dto)
        async for log in self._repository.stream_filtered(filters, self._chunk_size):
            assert log.id is not None
            assert log.created_at is not None
            buffer = io.StringIO()
            writer = csv.writer(buffer)
            writer.writerow(
                [
                    str(log.id),
                    log.city_name,
                    convert_temperature(log.temperature_c, log.unit),
                    log.weather_description,
                    log.unit.value,
                    log.served_from_cache,
                    log.client_ip,
                    log.created_at.isoformat(),
                ]
            )
            yield buffer.getvalue()
