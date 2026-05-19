from fastapi import APIRouter, Depends

from weather_app.bootstrap import AppContainer
from weather_app.presentation.dependencies import get_client_ip, get_container
from weather_app.presentation.mappers import output_to_weather_response, request_to_query_input
from weather_app.presentation.schemas.weather import WeatherQueryRequest, WeatherQueryResponse

router = APIRouter(prefix="/weather", tags=["weather"])


@router.post("/queries", response_model=WeatherQueryResponse, status_code=200)
async def create_weather_query(
    body: WeatherQueryRequest,
    container: AppContainer = Depends(get_container),
    client_ip: str = Depends(get_client_ip),
) -> WeatherQueryResponse:
    input_dto = request_to_query_input(body, client_ip)
    output_dto = await container.query_weather_uc.execute(input_dto)
    return output_to_weather_response(output_dto)
