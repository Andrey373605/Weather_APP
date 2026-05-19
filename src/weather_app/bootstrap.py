from dataclasses import dataclass

from weather_app.application.interfaces.resources import Connectable
from weather_app.application.use_cases.export_weather_history_csv import ExportWeatherHistoryCsvUseCase
from weather_app.application.use_cases.list_weather_history import ListWeatherHistoryUseCase
from weather_app.application.use_cases.query_weather import QueryWeatherUseCase
from weather_app.config import Settings
from weather_app.infrastructure.openweather.provider import OpenWeatherProvider
from weather_app.infrastructure.openweather.http_client import HttpClientResource
from weather_app.infrastructure.persistence.postgres import PostgresResource
from weather_app.infrastructure.persistence.weather_query_repository import (
    SqlAlchemyWeatherQueryRepository,
)
from weather_app.infrastructure.redis.client import RedisResource
from weather_app.infrastructure.redis.redis_rate_limiter import RedisRateLimiter
from weather_app.infrastructure.redis.weather_cache import RedisWeatherCache


@dataclass
class AppContainer:
    settings: Settings
    postgres: PostgresResource
    redis: RedisResource
    http_client: HttpClientResource
    query_weather_uc: QueryWeatherUseCase
    list_history_uc: ListWeatherHistoryUseCase
    export_history_csv_uc: ExportWeatherHistoryCsvUseCase

    @property
    def connectables(self) -> list[Connectable]:
        return [self.postgres, self.redis, self.http_client]

    async def startup(self) -> None:
        for resource in self.connectables:
            await resource.connect()

    async def shutdown(self) -> None:
        for resource in reversed(self.connectables):
            await resource.disconnect()

    async def ping_all(self) -> dict[str, bool]:
        return {
            "postgres": await self.postgres.ping(),
            "redis": await self.redis.ping(),
            "http_client": await self.http_client.ping(),
        }


def build_container(settings: Settings | None = None) -> AppContainer:
    settings = settings or Settings()

    postgres = PostgresResource(settings.database_url)
    redis = RedisResource(settings.redis_url)
    http_client = HttpClientResource(settings)

    weather_provider = OpenWeatherProvider(http_client, settings.openweather_api_key)
    weather_cache = RedisWeatherCache(redis)
    rate_limiter = RedisRateLimiter(
        redis,
        limit=settings.rate_limit_requests,
        window_seconds=settings.rate_limit_window_seconds,
        max_cached_buckets=settings.rate_limit_bucket_cache_size,
    )

    repository = SqlAlchemyWeatherQueryRepository(postgres)

    query_weather_uc = QueryWeatherUseCase(
        weather_provider=weather_provider,
        weather_cache=weather_cache,
        rate_limiter=rate_limiter,
        repository=repository,
        cache_ttl_seconds=settings.cache_ttl_seconds,
    )
    list_history_uc = ListWeatherHistoryUseCase(repository=repository)
    export_history_csv_uc = ExportWeatherHistoryCsvUseCase(repository=repository)

    return AppContainer(
        settings=settings,
        postgres=postgres,
        redis=redis,
        http_client=http_client,
        query_weather_uc=query_weather_uc,
        list_history_uc=list_history_uc,
        export_history_csv_uc=export_history_csv_uc,
    )
