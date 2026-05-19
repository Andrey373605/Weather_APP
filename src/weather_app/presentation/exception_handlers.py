import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from weather_app.domain.exceptions import (
    CityNotFoundException,
    DomainError,
    RateLimitExceededException,
    WeatherProviderUnavailableException,
)
from weather_app.infrastructure.exceptions import InfrastructureError
from weather_app.presentation.dependencies import get_client_ip
from weather_app.presentation.schemas.history import ErrorResponse

logger = logging.getLogger("weather_app.errors")


def _log_handled_exception(
    request: Request,
    *,
    status_code: int,
    error_code: str,
    exc: Exception,
) -> None:
    logger.log(
        logging.ERROR,
        "error_handled",
        exc_info=(type(exc), exc, exc.__traceback__),
        extra={
            "event": "error_handled",
            "method": request.method,
            "path": request.url.path,
            "ip": get_client_ip(request),
            "status_code": status_code,
            "error_code": error_code,
            "error_type": type(exc).__name__,
            "error_message": str(exc),
        },
    )


def register_exception_handlers(app: FastAPI, debug: bool = False) -> None:
    @app.exception_handler(CityNotFoundException)
    async def city_not_found_handler(
        request: Request,
        exc: CityNotFoundException,
    ) -> JSONResponse:
        _log_handled_exception(request, status_code=404, error_code="city_not_found", exc=exc)
        body = ErrorResponse(error="city_not_found", message=str(exc))
        return JSONResponse(status_code=404, content=body.model_dump())

    @app.exception_handler(RateLimitExceededException)
    async def rate_limit_handler(
        request: Request,
        exc: RateLimitExceededException,
    ) -> JSONResponse:
        _log_handled_exception(request, status_code=429, error_code="rate_limit_exceeded", exc=exc)
        body = ErrorResponse(error="rate_limit_exceeded", message=str(exc))
        return JSONResponse(status_code=429, content=body.model_dump())

    @app.exception_handler(WeatherProviderUnavailableException)
    async def provider_unavailable_handler(
        request: Request,
        exc: WeatherProviderUnavailableException,
    ) -> JSONResponse:
        _log_handled_exception(
            request, status_code=502, error_code="weather_provider_unavailable", exc=exc
        )
        body = ErrorResponse(error="weather_provider_unavailable", message=str(exc))
        return JSONResponse(status_code=502, content=body.model_dump())

    @app.exception_handler(InfrastructureError)
    async def infrastructure_error_handler(
        request: Request,
        exc: InfrastructureError,
    ) -> JSONResponse:
        _log_handled_exception(request, status_code=503, error_code="infrastructure_error", exc=exc)
        body = ErrorResponse(error="infrastructure_error", message=str(exc))
        return JSONResponse(status_code=503, content=body.model_dump())

    @app.exception_handler(DomainError)
    async def domain_error_handler(
        request: Request,
        exc: DomainError,
    ) -> JSONResponse:
        _log_handled_exception(request, status_code=400, error_code="domain_error", exc=exc)
        body = ErrorResponse(error="domain_error", message=str(exc))
        return JSONResponse(status_code=400, content=body.model_dump())

    @app.exception_handler(Exception)
    async def unhandled_error_handler(
        request: Request,
        exc: Exception,
    ) -> JSONResponse:
        _log_handled_exception(request, status_code=500, error_code="internal_server_error", exc=exc)
        message = str(exc) if debug else "Internal server error"
        body = ErrorResponse(error="internal_server_error", message=message)
        return JSONResponse(status_code=500, content=body.model_dump())
