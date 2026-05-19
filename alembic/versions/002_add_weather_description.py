from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "002"
down_revision: Union[str, None] = "001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "weather_queries",
        sa.Column(
            "weather_description",
            sa.String(length=512),
            nullable=False,
            server_default="",
        ),
    )
    op.alter_column(
        "weather_queries",
        "weather_description",
        server_default=None,
    )


def downgrade() -> None:
    op.drop_column("weather_queries", "weather_description")
