
"""Baseline railway infrastructure

Revision ID: 56c517865bc8
"""

from alembic import op
import sqlalchemy as sa

revision = "56c517865bc8"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "stations",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("code", sa.String(length=10), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("city", sa.String(length=100), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index("ix_stations_id", "stations", ["id"], unique=False)
    op.create_index("ix_stations_code", "stations", ["code"], unique=True)

    op.create_table(
        "railway_sections",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("section_code", sa.String(length=30), nullable=False),
        sa.Column("from_station_id", sa.Integer(), nullable=False),
        sa.Column("to_station_id", sa.Integer(), nullable=False),
        sa.Column("distance_km", sa.Float(), nullable=True),
        sa.Column("track_count", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.ForeignKeyConstraint(["from_station_id"], ["stations.id"]),
        sa.ForeignKeyConstraint(["to_station_id"], ["stations.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("section_code"),
    )

    op.create_index(
        "ix_railway_sections_id",
        "railway_sections",
        ["id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_table("railway_sections")
    op.drop_index("ix_stations_code", table_name="stations")
    op.drop_index("ix_stations_id", table_name="stations")
    op.drop_table("stations")
