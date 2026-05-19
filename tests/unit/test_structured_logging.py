import json
import logging
from io import StringIO
from unittest.mock import AsyncMock

import pytest
from httpx import ASGITransport, AsyncClient

from weather_app.application.use_cases.query_weather import QueryWeatherUseCase
from weather_app.infrastructure.logging.setup import JsonLogFormatter, configure_logging
from weather_app.infrastructure.logging.structured import log_event
from weather_app.main import create_app
from weather_app.presentation.dependencies import get_container


@pytest.fixture
def log_capture():
    stream = StringIO()
    handler = logging.StreamHandler(stream)
    handler.setFormatter(JsonLogFormatter())
    test_logger = logging.getLogger("weather_app.test")
    test_logger.handlers.clear()
    test_logger.addHandler(handler)
    test_logger.setLevel(logging.INFO)
    test_logger.propagate = False
    yield stream, test_logger
    test_logger.handlers.clear()


def test_log_event_emits_parseable_json(log_capture):
    stream, test_logger = log_capture
    log_event(test_logger, "request_started", method="POST", path="/api/v1/weather", ip="127.0.0.1")

    payload = json.loads(stream.getvalue().strip())
    assert payload["event"] == "request_started"
    assert payload["method"] == "POST"
    assert payload["path"] == "/api/v1/weather"
    assert payload["ip"] == "127.0.0.1"


@pytest.mark.asyncio
async def test_middleware_logs_request_started_and_finished(capsys):
    configure_logging("INFO")

    mock_rate_limiter = AsyncMock()
    mock_rate_limiter.is_allowed = AsyncMock(return_value=False)
    mock_repository = AsyncMock()

    query_uc = QueryWeatherUseCase(
        weather_provider=AsyncMock(),
        weather_cache=AsyncMock(),
        rate_limiter=mock_rate_limiter,
        repository=mock_repository,
        cache_ttl_seconds=300,
    )

    from unittest.mock import MagicMock

    mock_container = MagicMock()
    mock_container.query_weather_uc = query_uc

    app = create_app()
    app.dependency_overrides[get_container] = lambda: mock_container

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post(
            "/api/v1/weather/queries",
            json={"city": "London", "unit": "CELSIUS"},
        )

    assert response.status_code == 429

    lines = [
        json.loads(line)
        for line in capsys.readouterr().out.strip().splitlines()
        if line.startswith("{")
    ]
    events = [line["event"] for line in lines]
    assert "request_started" in events
    assert "request_finished" in events
    assert "error_handled" in events

    started = next(line for line in lines if line["event"] == "request_started")
    assert started["method"] == "POST"
    assert started["ip"] == "127.0.0.1"

    finished = next(line for line in lines if line["event"] == "request_finished")
    assert finished["status_code"] == 429
    assert finished["duration_ms"] >= 0

    error = next(line for line in lines if line["event"] == "error_handled")
    assert error["status_code"] == 429
    assert error["error_code"] == "rate_limit_exceeded"
    assert "traceback" in error
