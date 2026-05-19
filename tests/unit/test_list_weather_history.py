from datetime import UTC, datetime
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest

from weather_app.application.dtos import ListHistoryInputDTO
from weather_app.application.use_cases.list_weather_history import ListWeatherHistoryUseCase
from weather_app.domain.entities import WeatherQueryLog
from weather_app.domain.enums import TemperatureUnit


@pytest.mark.asyncio
async def test_list_history_passes_filters_and_pagination():
    mock_repo = AsyncMock()
    log = WeatherQueryLog(
        id=uuid4(),
        city_name="London, GB",
        temperature_c=20.0,
        weather_description="partly cloudy",
        unit=TemperatureUnit.CELSIUS,
        served_from_cache=False,
        client_ip="10.0.0.1",
        created_at=datetime.now(UTC),
    )
    mock_repo.list_filtered = AsyncMock(return_value=([log], 1))

    use_case = ListWeatherHistoryUseCase(repository=mock_repo)
    date_from = datetime(2026, 1, 1, tzinfo=UTC)
    date_to = datetime(2026, 12, 31, tzinfo=UTC)
    input_dto = ListHistoryInputDTO(
        city_name="London",
        date_from=date_from,
        date_to=date_to,
        page=2,
        page_size=10,
    )

    result = await use_case.execute(input_dto)

    mock_repo.list_filtered.assert_awaited_once()
    filters, pagination = mock_repo.list_filtered.call_args[0]
    assert filters.city_name == "London"
    assert filters.date_from == date_from
    assert filters.date_to == date_to
    assert pagination.page == 2
    assert pagination.page_size == 10
    assert pagination.offset == 10

    assert result.total == 1
    assert result.page == 2
    assert result.page_size == 10
    assert len(result.items) == 1
    assert result.items[0].city_name == "London, GB"
    assert result.items[0].weather_description == "partly cloudy"
