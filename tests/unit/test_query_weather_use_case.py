from unittest.mock import AsyncMock

import pytest

from weather_app.application.dtos import QueryWeatherInputDTO
from weather_app.application.mappers import build_cache_key, celsius_to_fahrenheit
from weather_app.application.use_cases.query_weather import QueryWeatherUseCase
from weather_app.domain.enums import TemperatureUnit


@pytest.mark.asyncio
async def test_cache_hit_skips_provider_and_marks_served_from_cache(
    query_weather_use_case,
    mock_weather_provider,
    mock_weather_cache,
    mock_repository,
    sample_snapshot,
    query_input,
):
    mock_weather_cache.get = AsyncMock(return_value=sample_snapshot)

    result = await query_weather_use_case.execute(query_input)

    mock_weather_provider.resolve_city.assert_not_called()
    mock_weather_provider.fetch_weather_at.assert_not_called()
    mock_weather_cache.get.assert_awaited_once_with(build_cache_key("London"))
    mock_weather_cache.set.assert_not_called()
    assert result.served_from_cache is True
    assert result.city_name == "London, GB"
    assert result.temperature == 15.5

    created_log = mock_repository.create.call_args[0][0]
    assert created_log.served_from_cache is True
    assert created_log.weather_description == sample_snapshot.description


@pytest.mark.asyncio
async def test_cache_miss_calls_provider_and_sets_cache(
    query_weather_use_case,
    mock_weather_provider,
    mock_weather_cache,
    mock_repository,
    sample_snapshot,
    query_input,
):
    mock_weather_cache.get = AsyncMock(return_value=None)

    result = await query_weather_use_case.execute(query_input)

    mock_weather_cache.get.assert_awaited_once_with(build_cache_key("London"))
    mock_weather_provider.resolve_city.assert_awaited_once_with("London")
    mock_weather_provider.fetch_weather_at.assert_awaited_once()
    mock_weather_cache.set.assert_awaited_once_with(
        build_cache_key("London"), sample_snapshot, 300
    )
    assert result.served_from_cache is False

    created_log = mock_repository.create.call_args[0][0]
    assert created_log.served_from_cache is False
    assert created_log.weather_description == sample_snapshot.description


@pytest.mark.asyncio
async def test_fahrenheit_conversion_on_response(
    query_weather_use_case,
    mock_weather_cache,
    sample_snapshot,
):
    mock_weather_cache.get = AsyncMock(return_value=sample_snapshot)
    input_dto = QueryWeatherInputDTO(
        city_query="London",
        unit=TemperatureUnit.FAHRENHEIT,
        client_ip="127.0.0.1",
    )

    result = await query_weather_use_case.execute(input_dto)

    expected = round(celsius_to_fahrenheit(15.5), 2)
    assert result.unit == TemperatureUnit.FAHRENHEIT
    assert result.temperature == expected


@pytest.mark.asyncio
async def test_cache_hit_uses_normalized_city_query_key(
    query_weather_use_case,
    mock_weather_provider,
    mock_weather_cache,
    sample_snapshot,
):
    mock_weather_cache.get = AsyncMock(return_value=sample_snapshot)
    input_dto = QueryWeatherInputDTO(
        city_query="  LoNdOn ",
        unit=TemperatureUnit.CELSIUS,
        client_ip="127.0.0.1",
    )

    await query_weather_use_case.execute(input_dto)

    mock_weather_cache.get.assert_awaited_once_with(build_cache_key("  LoNdOn "))
    mock_weather_provider.resolve_city.assert_not_called()
    mock_weather_provider.fetch_weather_at.assert_not_called()
