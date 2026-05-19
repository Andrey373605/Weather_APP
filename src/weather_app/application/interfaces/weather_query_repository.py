from abc import ABC, abstractmethod
from collections.abc import AsyncIterator

from weather_app.application.history_query import HistoryFilters, Pagination
from weather_app.domain.entities import WeatherQueryLog


class WeatherQueryRepository(ABC):
    @abstractmethod
    async def create(self, log: WeatherQueryLog) -> WeatherQueryLog: ...

    @abstractmethod
    async def list_filtered(
        self,
        filters: HistoryFilters,
        pagination: Pagination,
    ) -> tuple[list[WeatherQueryLog], int]: ...

    @abstractmethod
    async def stream_filtered(
        self,
        filters: HistoryFilters,
        chunk_size: int,
    ) -> AsyncIterator[WeatherQueryLog]: ...
