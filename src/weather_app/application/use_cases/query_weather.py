from weather_app.application.dtos import QueryWeatherInputDTO, QueryWeatherOutputDTO
from weather_app.application.mappers import (
    build_cache_key,
    snapshot_to_output_dto,
    snapshot_to_query_log,
)
from weather_app.application.interfaces.rate_limiter import RateLimiter
from weather_app.application.interfaces.weather_cache import WeatherCache
from weather_app.application.interfaces.weather_provider import WeatherProvider
from weather_app.application.interfaces.weather_query_repository import WeatherQueryRepository
from weather_app.domain.exceptions import RateLimitExceededException


class QueryWeatherUseCase:
    def __init__(
        self,
        weather_provider: WeatherProvider,
        weather_cache: WeatherCache,
        rate_limiter: RateLimiter,
        repository: WeatherQueryRepository,
        cache_ttl_seconds: int,
    ) -> None:
        self._weather_provider = weather_provider
        self._weather_cache = weather_cache
        self._rate_limiter = rate_limiter
        self._repository = repository
        self._cache_ttl_seconds = cache_ttl_seconds

    async def execute(self, dto: QueryWeatherInputDTO) -> QueryWeatherOutputDTO:
        if not await self._rate_limiter.is_allowed(dto.client_ip):
            raise RateLimitExceededException(dto.client_ip)

        cache_key = build_cache_key(dto.city_query)
        snapshot = await self._weather_cache.get(cache_key)
        served_from_cache = snapshot is not None

        if snapshot is None:
            canonical_name, coordinates = await self._weather_provider.resolve_city(dto.city_query)
            snapshot = await self._weather_provider.fetch_weather_at(canonical_name, coordinates)
            await self._weather_cache.set(cache_key, snapshot, self._cache_ttl_seconds)

        log = snapshot_to_query_log(snapshot, dto.unit, served_from_cache, dto.client_ip)
        await self._repository.create(log)

        return snapshot_to_output_dto(snapshot, dto.unit, served_from_cache)
