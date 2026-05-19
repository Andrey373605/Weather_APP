import logging
import time

import httpx

from weather_app.application.interfaces.weather_provider import WeatherProvider
from weather_app.application.weather_read_model import Coordinates, WeatherSnapshot
from weather_app.domain.exceptions import (
    CityNotFoundException,
    WeatherProviderUnavailableException,
)
from weather_app.infrastructure.logging.structured import log_event
from weather_app.infrastructure.openweather.http_client import HttpClientResource
from weather_app.infrastructure.openweather.mappers import (
    current_weather_response_to_snapshot,
    geocode_response_to_city,
)

logger = logging.getLogger("weather_app.openweather")
OPENWEATHER_API = "openweathermap"


class OpenWeatherProvider(WeatherProvider):
    def __init__(self, http_client: HttpClientResource, api_key: str) -> None:
        self._http = http_client
        self._api_key = api_key

    def _log_external_call(
        self,
        *,
        endpoint: str,
        latency_ms: float,
        status: str,
    ) -> None:
        log_event(
            logger,
            "external_api_call",
            api=OPENWEATHER_API,
            endpoint=endpoint,
            latency_ms=latency_ms,
            status=status,
        )

    async def resolve_city(self, city_query: str) -> tuple[str, Coordinates]:
        start = time.perf_counter()
        endpoint = "geo/1.0/direct"
        try:
            response = await self._http.client.get(
                "/geo/1.0/direct",
                params={"q": city_query, "limit": 1, "appid": self._api_key},
            )
            response.raise_for_status()
            result = geocode_response_to_city(response.json(), city_query)
            self._log_external_call(
                endpoint=endpoint,
                latency_ms=round((time.perf_counter() - start) * 1000, 2),
                status="ok",
            )
            return result
        except CityNotFoundException:
            self._log_external_call(
                endpoint=endpoint,
                latency_ms=round((time.perf_counter() - start) * 1000, 2),
                status="not_found",
            )
            raise
        except httpx.HTTPStatusError as exc:
            self._log_external_call(
                endpoint=endpoint,
                latency_ms=round((time.perf_counter() - start) * 1000, 2),
                status=f"http_{exc.response.status_code}",
            )
            if exc.response.status_code == 404:
                raise CityNotFoundException(city_query) from exc
            raise WeatherProviderUnavailableException(
                f"Geocoding API error: {exc.response.status_code}"
            ) from exc
        except httpx.HTTPError as exc:
            self._log_external_call(
                endpoint=endpoint,
                latency_ms=round((time.perf_counter() - start) * 1000, 2),
                status="error",
            )
            raise WeatherProviderUnavailableException("Geocoding service unavailable") from exc

    async def fetch_weather_at(
        self,
        city_name: str,
        coordinates: Coordinates,
    ) -> WeatherSnapshot:
        start = time.perf_counter()
        endpoint = "data/2.5/weather"
        try:
            response = await self._http.client.get(
                "/data/2.5/weather",
                params={
                    "lat": coordinates.lat,
                    "lon": coordinates.lon,
                    "units": "metric",
                    "appid": self._api_key,
                },
            )
            response.raise_for_status()
            result = current_weather_response_to_snapshot(
                response.json(), city_name, coordinates
            )
            self._log_external_call(
                endpoint=endpoint,
                latency_ms=round((time.perf_counter() - start) * 1000, 2),
                status="ok",
            )
            return result
        except httpx.HTTPStatusError as exc:
            self._log_external_call(
                endpoint=endpoint,
                latency_ms=round((time.perf_counter() - start) * 1000, 2),
                status=f"http_{exc.response.status_code}",
            )
            raise WeatherProviderUnavailableException(
                f"Weather API error: {exc.response.status_code}"
            ) from exc
        except httpx.HTTPError as exc:
            self._log_external_call(
                endpoint=endpoint,
                latency_ms=round((time.perf_counter() - start) * 1000, 2),
                status="error",
            )
            raise WeatherProviderUnavailableException("Weather service unavailable") from exc
