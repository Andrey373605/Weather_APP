from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine

from weather_app.application.interfaces.resources import Connectable
from weather_app.infrastructure.exceptions import PersistenceError
from weather_app.infrastructure.persistence.base import Base


class PostgresResource(Connectable):
    def __init__(self, database_url: str) -> None:
        self._database_url = database_url
        self._engine: AsyncEngine | None = None
        self._session_factory: async_sessionmaker[AsyncSession] | None = None

    @property
    def session_factory(self) -> async_sessionmaker[AsyncSession]:
        if self._session_factory is None:
            raise RuntimeError("PostgresResource is not connected")
        return self._session_factory

    async def connect(self) -> None:
        self._engine = create_async_engine(self._database_url, echo=False)
        self._session_factory = async_sessionmaker(
            self._engine,
            class_=AsyncSession,
            expire_on_commit=False,
        )

    async def disconnect(self) -> None:
        if self._engine is not None:
            await self._engine.dispose()
            self._engine = None
            self._session_factory = None

    async def ping(self) -> bool:
        if self._engine is None:
            return False
        try:
            async with self._engine.connect() as conn:
                await conn.execute(text("SELECT 1"))
            return True
        except Exception:
            return False

    async def create_tables(self) -> None:
        if self._engine is None:
            raise RuntimeError("PostgresResource is not connected")
        async with self._engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
