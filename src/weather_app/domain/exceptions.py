class DomainError(Exception):
    pass


class CityNotFoundException(DomainError):
    def __init__(self, city_query: str) -> None:
        self.city_query = city_query
        super().__init__(f"City not found: {city_query}")


class RateLimitExceededException(DomainError):
    def __init__(self, client_ip: str) -> None:
        self.client_ip = client_ip
        super().__init__(f"Rate limit exceeded for IP: {client_ip}")


class WeatherProviderUnavailableException(DomainError):
    def __init__(self, message: str = "Weather provider is temporarily unavailable") -> None:
        super().__init__(message)
