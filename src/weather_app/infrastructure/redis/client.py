from redis.asyncio import Redis
from redis.exceptions import RedisError

from weather_app.application.interfaces.resources import Connectable


class RedisResource(Connectable):
    def __init__(self, redis_url: str) -> None:
        self._redis_url = redis_url
        self._client: Redis | None = None

    @property
    def client(self) -> Redis:
        if self._client is None:
            raise RuntimeError("RedisResource is not connected")
        return self._client

    async def connect(self) -> None:
        self._client = Redis.from_url(self._redis_url, decode_responses=True)

    async def disconnect(self) -> None:
        if self._client is not None:
            await self._client.aclose()
            self._client = None

    async def ping(self) -> bool:
        if self._client is None:
            return False
        try:
            return bool(await self._client.ping())
        except RedisError:
            return False
