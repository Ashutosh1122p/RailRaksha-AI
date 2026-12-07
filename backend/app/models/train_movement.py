
from datetime import datetime

from sqlalchemy import (
    String,
    ForeignKey,
    DateTime,
    Integer,
    UniqueConstraint,
    CheckConstraint
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.connection import Base


class TrainMovement(Base):
    __tablename__ = "train_movements"

    __table_args__ = (
        UniqueConstraint(
            "timetable_version_id",
            "train_id",
            "sequence_no",
            name="uq_movement_version_train_sequence"
        ),
        CheckConstraint(
            "planned_exit_at > planned_entry_at",
            name="ck_movement_valid_time"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    timetable_version_id: Mapped[int] = mapped_column(
        ForeignKey("timetable_versions.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    train_id: Mapped[int] = mapped_column(
        ForeignKey("trains.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    section_id: Mapped[int] = mapped_column(
        ForeignKey("railway_sections.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    track_id: Mapped[int | None] = mapped_column(
        ForeignKey("tracks.id", ondelete="RESTRICT"),
        nullable=True,
        index=True
    )

    sequence_no: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    planned_entry_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False
    )

    planned_exit_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False
    )

    direction: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True
    )
