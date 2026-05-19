import json
from datetime import UTC, datetime

from redis.exceptions import RedisError

from weather_app.application.interfaces.weather_cache import WeatherCache
from weather_app.application.weather_read_model import Coordinates, WeatherSnapshot
from weather_app.infrastructure.exceptions import CacheError
from weather_app.infrastructure.redis.client import RedisResource


class RedisWeatherCache(WeatherCache):
    KEY_PREFIX = "weather:cache:"

    def __init__(self, redis_resource: RedisResource) -> None:
        self._redis = redis_resource

    def _full_key(self, cache_key: str) -> str:
        return f"{self.KEY_PREFIX}{cache_key}"

    async def get(self, cache_key: str) -> WeatherSnapshot | None:
        try:
            raw = await self._redis.client.get(self._full_key(cache_key))
            if raw is None:
                return None
            data = json.loads(raw)
            cached_at = datetime.fromisoformat(data["cached_at"])
            return WeatherSnapshot(
                city_name=data["city_name"],
                coordinates=Coordinates(lat=data["lat"], lon=data["lon"]),
                temperature_c=data["temperature_c"],
                description=data["description"],
                cached_at=cached_at,
            )
        except (RedisError, json.JSONDecodeError, KeyError, ValueError) as exc:
            raise CacheError("Failed to read weather cache") from exc

    async def set(self, cache_key: str, snapshot: WeatherSnapshot, ttl_seconds: int) -> None:
        cached_at = snapshot.cached_at or datetime.now(UTC)
        payload = json.dumps(
            {
                "city_name": snapshot.city_name,
                "lat": snapshot.coordinates.lat,
                "lon": snapshot.coordinates.lon,
                "temperature_c": snapshot.temperature_c,
                "description": snapshot.description,
                "cached_at": cached_at.isoformat(),
            }
        )
        try:
            await self._redis.client.setex(self._full_key(cache_key), ttl_seconds, payload)
        except RedisError as exc:
            raise CacheError("Failed to write weather cache") from exc
