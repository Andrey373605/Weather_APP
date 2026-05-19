from unittest.mock import AsyncMock

import pytest

from weather_app.application.dtos import QueryWeatherInputDTO
from weather_app.application.use_cases.query_weather import QueryWeatherUseCase
from weather_app.domain.enums import TemperatureUnit
from weather_app.domain.exceptions import RateLimitExceededException


@pytest.mark.asyncio
async def test_rate_limit_exceeded_raises_without_side_effects(
    mock_weather_provider,
    mock_weather_cache,
    mock_repository,
    query_input,
):
    mock_rate_limiter = AsyncMock()
    mock_rate_limiter.is_allowed = AsyncMock(return_value=False)

    use_case = QueryWeatherUseCase(
        weather_provider=mock_weather_provider,
        weather_cache=mock_weather_cache,
        rate_limiter=mock_rate_limiter,
        repository=mock_repository,
        cache_ttl_seconds=300,
    )

    with pytest.raises(RateLimitExceededException):
        await use_case.execute(query_input)

    mock_weather_provider.resolve_city.assert_not_called()
    mock_weather_provider.fetch_weather_at.assert_not_called()
    mock_weather_cache.get.assert_not_called()
    mock_weather_cache.set.assert_not_called()
    mock_repository.create.assert_not_called()


@pytest.mark.asyncio
async def test_rate_limiter_checked_with_client_ip(
    mock_weather_provider,
    mock_weather_cache,
    mock_repository,
):
    mock_rate_limiter = AsyncMock()
    mock_rate_limiter.is_allowed = AsyncMock(return_value=True)

    use_case = QueryWeatherUseCase(
        weather_provider=mock_weather_provider,
        weather_cache=mock_weather_cache,
        rate_limiter=mock_rate_limiter,
        repository=mock_repository,
        cache_ttl_seconds=300,
    )

    input_dto = QueryWeatherInputDTO(
        city_query="Paris",
        unit=TemperatureUnit.CELSIUS,
        client_ip="192.168.1.10",
    )
    mock_weather_cache.get = AsyncMock(return_value=None)

    await use_case.execute(input_dto)

    mock_rate_limiter.is_allowed.assert_awaited_once_with("192.168.1.10")
