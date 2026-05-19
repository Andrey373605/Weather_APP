import logging
import time

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

from weather_app.infrastructure.logging.structured import log_event
from weather_app.presentation.dependencies import get_client_ip

logger = logging.getLogger("weather_app.http")


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        start = time.perf_counter()
        ip = get_client_ip(request)
        method = request.method
        path = request.url.path

        log_event(logger, "request_started", method=method, path=path, ip=ip)

        response: Response | None = None
        try:
            response = await call_next(request)
            return response
        finally:
            duration_ms = round((time.perf_counter() - start) * 1000, 2)
            status_code = response.status_code if response is not None else 500
            log_event(
                logger,
                "request_finished",
                method=method,
                path=path,
                ip=ip,
                status_code=status_code,
                duration_ms=duration_ms,
            )
