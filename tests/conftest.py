from datetime import UTC, datetime
from unittest.mock import AsyncMock

import pytest

from weather_app.application.dtos import QueryWeatherInputDTO
from weather_app.application.use_cases.query_weather import QueryWeatherUseCase
from weather_app.application.weather_read_model import Coordinates, WeatherSnapshot
from weather_app.domain.enums import TemperatureUnit


@pytest.fixture
def sample_snapshot() -> WeatherSnapshot:
    return WeatherSnapshot(
        city_name="London, GB",
        coordinates=Coordinates(lat=51.5074, lon=-0.1278),
        temperature_c=15.5,
        description="clear sky",
        cached_at=datetime.now(UTC),
    )


@pytest.fixture
def query_input() -> QueryWeatherInputDTO:
    return QueryWeatherInputDTO(
        city_query="London",
        unit=TemperatureUnit.CELSIUS,
        client_ip="127.0.0.1",
    )


@pytest.fixture
def mock_weather_provider(sample_snapshot):
    provider = AsyncMock()
    provider.resolve_city = AsyncMock(
        return_value=(sample_snapshot.city_name, sample_snapshot.coordinates)
    )
    provider.fetch_weather_at = AsyncMock(return_value=sample_snapshot)
    return provider


@pytest.fixture
def mock_weather_cache():
    return AsyncMock()


@pytest.fixture
def mock_rate_limiter():
    limiter = AsyncMock()
    limiter.is_allowed = AsyncMock(return_value=True)
    return limiter


@pytest.fixture
def mock_repository():
    repo = AsyncMock()

    async def _create(log):
        from uuid import uuid4

        log.id = uuid4()
        log.created_at = datetime.now(UTC)
        return log

    repo.create = AsyncMock(side_effect=_create)
    return repo


@pytest.fixture
def query_weather_use_case(
    mock_weather_provider,
    mock_weather_cache,
    mock_rate_limiter,
    mock_repository,
) -> QueryWeatherUseCase:
    return QueryWeatherUseCase(
        weather_provider=mock_weather_provider,
        weather_cache=mock_weather_cache,
        rate_limiter=mock_rate_limiter,
        repository=mock_repository,
        cache_ttl_seconds=300,
    )
