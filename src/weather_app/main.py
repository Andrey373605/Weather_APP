from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI

from weather_app.bootstrap import AppContainer, build_container
from weather_app.config import Settings
from weather_app.infrastructure.logging.setup import configure_logging
from weather_app.presentation.api.v1.router import api_v1_router
from weather_app.presentation.dependencies import get_container
from weather_app.presentation.exception_handlers import register_exception_handlers
from weather_app.presentation.middleware.request_logging import RequestLoggingMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = Settings()
    container = build_container(settings)
    await container.startup()
    app.state.container = container
    yield
    await container.shutdown()


def create_app() -> FastAPI:
    settings = Settings()
    configure_logging(settings.log_level)
    app = FastAPI(title="Weather API", version="0.1.0", lifespan=lifespan)
    app.add_middleware(RequestLoggingMiddleware)
    register_exception_handlers(app, debug=settings.app_debug)
    app.include_router(api_v1_router)

    @app.get("/health")
    async def health(container: AppContainer = Depends(get_container)) -> dict:
        pings = await container.ping_all()
        healthy = all(pings.values())
        return {"status": "ok" if healthy else "degraded", "components": pings}

    return app


app = create_app()
