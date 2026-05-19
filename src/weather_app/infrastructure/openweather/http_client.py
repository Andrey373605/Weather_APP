import httpx

from weather_app.application.interfaces.resources import Connectable
from weather_app.config import Settings


class HttpClientResource(Connectable):
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client: httpx.AsyncClient | None = None

    @property
    def client(self) -> httpx.AsyncClient:
        if self._client is None:
            raise RuntimeError("HttpClientResource is not connected")
        return self._client

    async def connect(self) -> None:
        self._client = httpx.AsyncClient(
            base_url=self._settings.openweather_base_url,
            timeout=httpx.Timeout(10.0),
        )

    async def disconnect(self) -> None:
        if self._client is not None:
            await self._client.aclose()
            self._client = None

    async def ping(self) -> bool:
        if self._client is None:
            return False
        try:
            response = await self._client.get("/")
            return response.status_code < 500
        except httpx.HTTPError:
            return False
