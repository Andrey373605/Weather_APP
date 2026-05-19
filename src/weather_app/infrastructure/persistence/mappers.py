from weather_app.domain.entities import WeatherQueryLog
from weather_app.domain.enums import TemperatureUnit
from weather_app.infrastructure.persistence.models import WeatherQueryModel


def orm_to_domain(model: WeatherQueryModel) -> WeatherQueryLog:
    return WeatherQueryLog(
        id=model.id,
        city_name=model.city_name,
        temperature_c=float(model.temperature_c),
        weather_description=model.weather_description,
        unit=TemperatureUnit(model.unit),
        served_from_cache=model.served_from_cache,
        client_ip=model.client_ip,
        created_at=model.created_at,
    )


def domain_to_orm(log: WeatherQueryLog) -> WeatherQueryModel:
    return WeatherQueryModel(
        id=log.id,
        city_name=log.city_name,
        temperature_c=log.temperature_c,
        weather_description=log.weather_description,
        unit=log.unit.value,
        served_from_cache=log.served_from_cache,
        client_ip=log.client_ip,
        created_at=log.created_at,
    )
