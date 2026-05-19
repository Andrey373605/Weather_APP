from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "weather_queries",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("city_name", sa.String(length=255), nullable=False),
        sa.Column("temperature_c", sa.Numeric(precision=6, scale=2), nullable=False),
        sa.Column("unit", sa.String(length=20), nullable=False),
        sa.Column("served_from_cache", sa.Boolean(), nullable=False),
        sa.Column("client_ip", sa.String(length=45), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_weather_queries_city_name", "weather_queries", ["city_name"])
    op.create_index("ix_weather_queries_created_at", "weather_queries", ["created_at"])


def downgrade() -> None:
    op.drop_index("ix_weather_queries_created_at", table_name="weather_queries")
    op.drop_index("ix_weather_queries_city_name", table_name="weather_queries")
    op.drop_table("weather_queries")
