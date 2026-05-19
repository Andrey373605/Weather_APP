from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = "postgresql+asyncpg://weather:weather@localhost:5432/weather_db"
    redis_url: str = "redis://localhost:6379/0"
    openweather_api_key: str = ""

    cache_ttl_seconds: int = 300
    rate_limit_requests: int = 30
    rate_limit_window_seconds: int = 60
    rate_limit_bucket_cache_size: int = 10_000

    log_level: str = "INFO"
    app_debug: bool = False

    openweather_base_url: str = "https://api.openweathermap.org"
