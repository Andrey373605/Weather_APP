from abc import ABC, abstractmethod

from weather_app.application.weather_read_model import Coordinates, WeatherSnapshot


class WeatherProvider(ABC):
    @abstractmethod
    async def resolve_city(self, city_query: str) -> tuple[str, Coordinates]: ...

    @abstractmethod
    async def fetch_weather_at(
        self,
        city_name: str,
        coordinates: Coordinates,
    ) -> WeatherSnapshot: ...
