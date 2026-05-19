from collections.abc import AsyncIterator

from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError

from weather_app.application.interfaces.weather_query_repository import WeatherQueryRepository
from weather_app.application.history_query import HistoryFilters, Pagination
from weather_app.domain.entities import WeatherQueryLog
from weather_app.infrastructure.exceptions import PersistenceError
from weather_app.infrastructure.persistence.mappers import domain_to_orm, orm_to_domain
from weather_app.infrastructure.persistence.models import WeatherQueryModel
from weather_app.infrastructure.persistence.postgres import PostgresResource


class SqlAlchemyWeatherQueryRepository(WeatherQueryRepository):
    def __init__(self, postgres: PostgresResource) -> None:
        self._postgres = postgres

    @property
    def _session_factory(self):
        return self._postgres.session_factory

    def _apply_filters(self, stmt, filters: HistoryFilters):
        if filters.city_name is not None:
            stmt = stmt.where(WeatherQueryModel.city_name.ilike(f"%{filters.city_name}%"))
        if filters.date_from is not None:
            stmt = stmt.where(WeatherQueryModel.created_at >= filters.date_from)
        if filters.date_to is not None:
            stmt = stmt.where(WeatherQueryModel.created_at <= filters.date_to)
        return stmt

    async def create(self, log: WeatherQueryLog) -> WeatherQueryLog:
        model = domain_to_orm(log)
        try:
            async with self._session_factory() as session:
                session.add(model)
                await session.commit()
                await session.refresh(model)
                return orm_to_domain(model)
        except SQLAlchemyError as exc:
            raise PersistenceError("Failed to create weather query log") from exc

    async def list_filtered(
        self,
        filters: HistoryFilters,
        pagination: Pagination,
    ) -> tuple[list[WeatherQueryLog], int]:
        try:
            async with self._session_factory() as session:
                count_stmt = select(func.count()).select_from(WeatherQueryModel)
                count_stmt = self._apply_filters(count_stmt, filters)
                total = (await session.execute(count_stmt)).scalar_one()

                stmt = select(WeatherQueryModel).order_by(WeatherQueryModel.created_at.desc())
                stmt = self._apply_filters(stmt, filters)
                stmt = stmt.offset(pagination.offset).limit(pagination.page_size)
                result = await session.execute(stmt)
                logs = [orm_to_domain(row) for row in result.scalars().all()]
                return logs, total
        except SQLAlchemyError as exc:
            raise PersistenceError("Failed to list weather query logs") from exc

    async def stream_filtered(
        self,
        filters: HistoryFilters,
        chunk_size: int,
    ) -> AsyncIterator[WeatherQueryLog]:
        try:
            async with self._session_factory() as session:
                stmt = select(WeatherQueryModel).order_by(WeatherQueryModel.created_at.desc())
                stmt = self._apply_filters(stmt, filters)
                result = await session.stream_scalars(stmt)
                batch: list[WeatherQueryLog] = []
                async for row in result:
                    batch.append(orm_to_domain(row))
                    if len(batch) >= chunk_size:
                        for log in batch:
                            yield log
                        batch = []
                for log in batch:
                    yield log
        except SQLAlchemyError as exc:
            raise PersistenceError("Failed to stream weather query logs") from exc
