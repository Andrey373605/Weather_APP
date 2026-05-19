from abc import ABC, abstractmethod

from weather_app.application.weather_read_model import WeatherSnapshot


class WeatherCache(ABC):
    @abstractmethod
    async def get(self, cache_key: str) -> WeatherSnapshot | None: ...

    @abstractmethod
    async def set(self, cache_key: str, snapshot: WeatherSnapshot, ttl_seconds: int) -> None: ...
