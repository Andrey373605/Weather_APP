from fastapi import Request

from weather_app.bootstrap import AppContainer


def get_container(request: Request) -> AppContainer:
    return request.app.state.container


def get_client_ip(request: Request) -> str:
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    if request.client is not None:
        return request.client.host
    return "unknown"
