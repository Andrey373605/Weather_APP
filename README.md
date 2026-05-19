# Weather Query Web Application

Web API to query current weather by city, store each query in PostgreSQL, and list or export query history.

## Stack

- Python, FastAPI, PostgreSQL
- OpenWeatherMap (current weather)
- Alembic migrations, environment-based configuration

## Installation

### Docker Compose

1. Copy `.env.sample` to `.env` and set `OPENWEATHER_API_KEY`.
2. Run:

```bash
docker compose up --build
```

The API is available at `http://localhost:8000`.

### Local

```bash
uv sync --group dev
uv run alembic upgrade head
uv run uvicorn weather_app.main:app --reload --app-dir src
```

Requires PostgreSQL and Redis (see `.env.sample`).

## Configuration

| Variable | Description |
|----------|-------------|
| `DATABASE_URL` | PostgreSQL connection URL |
| `REDIS_URL` | Redis URL (cache and rate limiting) |
| `OPENWEATHER_API_KEY` | OpenWeatherMap API key |
| `CACHE_TTL_SECONDS` | Cache TTL in seconds (default `300`) |
| `RATE_LIMIT_REQUESTS` | Max weather requests per IP per window (default `30`) |
| `RATE_LIMIT_WINDOW_SECONDS` | Rate limit window in seconds (default `60`) |

## Usage

### Query weather

`POST /api/v1/weather/queries`

```json
{ "city": "London", "unit": "CELSIUS" }
```

`unit` may be `CELSIUS` or `FAHRENHEIT`. Each request is saved to the database. If the same city was queried within the last 5 minutes, the response is served from cache (`served_from_cache: true`) with no external API call; a new history row is still created.

### Query history

`GET /api/v1/weather/queries`

- Pagination: `page` (default `1`), `page_size` (default `10`)
- Filters: `city` (case-insensitive substring), `date_from`, `date_to`

### Export history (CSV)

`GET /api/v1/weather/queries/export`

Same filters as history (`city`, `date_from`, `date_to`).

### Health check

`GET /health` — checks database connectivity and optional external API reachability.

### Rate limiting

Weather queries are limited per client IP (default 30 requests per minute). When exceeded, the API returns `429` with an error message and does not write to the database.

## Tests

```bash
uv run pytest
```
