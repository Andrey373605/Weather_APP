import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Numeric, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from weather_app.infrastructure.persistence.base import Base


class WeatherQueryModel(Base):
    __tablename__ = "weather_queries"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    city_name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    temperature_c: Mapped[float] = mapped_column(Numeric(6, 2), nullable=False)
    weather_description: Mapped[str] = mapped_column(String(512), nullable=False)
    unit: Mapped[str] = mapped_column(String(20), nullable=False)
    served_from_cache: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    client_ip: Mapped[str] = mapped_column(String(45), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        index=True,
    )
