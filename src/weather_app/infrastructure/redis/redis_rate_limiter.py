import asyncio
from collections import OrderedDict

from pyrate_limiter import Limiter, Rate, RedisBucket
from redis.exceptions import RedisError

from weather_app.application.interfaces.rate_limiter import RateLimiter
from weather_app.infrastructure.exceptions import CacheError
from weather_app.infrastructure.redis.client import RedisResource


class RedisRateLimiter(RateLimiter):
    KEY_PREFIX = "ratelimit:"

    def __init__(
        self,
        redis_resource: RedisResource,
        limit: int,
        window_seconds: int,
        max_cached_buckets: int = 10_000,
    ) -> None:
        self._redis = redis_resource
        self._rates = [Rate(limit, window_seconds * 1000)]
        self._max_cached_buckets = max_cached_buckets
        self._limiters: OrderedDict[str, Limiter] = OrderedDict()
        self._lock = asyncio.Lock()

    async def _limiter_for(self, client_key: str) -> Limiter:
        async with self._lock:
            limiter = self._limiters.get(client_key)
            if limiter is not None:
                self._limiters.move_to_end(client_key)
                return limiter

            bucket = await RedisBucket.init(
                self._rates,
                self._redis.client,
                f"{self.KEY_PREFIX}{client_key}",
            )
            limiter = Limiter(bucket)
            self._limiters[client_key] = limiter

            while len(self._limiters) > self._max_cached_buckets:
                _, evicted = self._limiters.popitem(last=False)
                evicted.close()

            return limiter

    async def is_allowed(self, key: str) -> bool:
        try:
            limiter = await self._limiter_for(key)
            return await limiter.try_acquire_async(blocking=False)
        except RedisError as exc:
            raise CacheError("Failed to check rate limit") from exc
