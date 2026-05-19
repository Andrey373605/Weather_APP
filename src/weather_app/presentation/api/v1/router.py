from fastapi import APIRouter

from weather_app.presentation.api.v1 import history, weather

api_v1_router = APIRouter(prefix="/api/v1")
api_v1_router.include_router(weather.router)
api_v1_router.include_router(history.router)
