from datetime import datetime

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse

from weather_app.bootstrap import AppContainer
from weather_app.presentation.dependencies import get_container
from weather_app.presentation.mappers import (
    list_output_to_response,
    query_params_to_export_input,
    query_params_to_list_input,
)
from weather_app.presentation.schemas.history import HistoryListResponse

router = APIRouter(prefix="/weather", tags=["history"])


@router.get("/queries", response_model=HistoryListResponse)
async def list_weather_queries(
    city: str | None = Query(default=None),
    date_from: datetime | None = Query(default=None),
    date_to: datetime | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    container: AppContainer = Depends(get_container),
) -> HistoryListResponse:
    input_dto = query_params_to_list_input(city, date_from, date_to, page, page_size)
    output_dto = await container.list_history_uc.execute(input_dto)
    return list_output_to_response(output_dto)


@router.get("/queries/export")
async def export_weather_queries(
    city: str | None = Query(default=None),
    date_from: datetime | None = Query(default=None),
    date_to: datetime | None = Query(default=None),
    container: AppContainer = Depends(get_container),
) -> StreamingResponse:
    input_dto = query_params_to_export_input(city, date_from, date_to)

    async def stream():
        async for chunk in container.export_history_csv_uc.execute(input_dto):
            yield chunk

    return StreamingResponse(
        stream(),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="weather_queries.csv"'},
    )
