
from datetime import datetime

from sqlalchemy import (
    String,
    DateTime,
    ForeignKey,
    Integer,
    Text,
    CheckConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.connection import Base


class ProposedBlock(Base):
    __tablename__ = "proposed_blocks"

    __table_args__ = (
        CheckConstraint(
            "planned_end_at > planned_start_at",
            name="ck_proposed_block_valid_time",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    block_code: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
        index=True,
    )

    optimization_run_id: Mapped[int] = mapped_column(
        ForeignKey("optimization_runs.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    section_id: Mapped[int] = mapped_column(
        ForeignKey("railway_sections.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    track_id: Mapped[int | None] = mapped_column(
        ForeignKey("tracks.id", ondelete="RESTRICT"),
        nullable=True,
        index=True,
    )

    planned_start_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
    )

    planned_end_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
    )

    total_duration_minutes: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="PROPOSED",
        nullable=False,
    )

    explanation: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )
