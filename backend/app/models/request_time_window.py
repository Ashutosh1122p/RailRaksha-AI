from datetime import datetime

from sqlalchemy import (
    ForeignKey, DateTime, CheckConstraint
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.connection import Base


class RequestTimeWindow(Base):
    __tablename__ = "request_time_windows"

    __table_args__ = (
        CheckConstraint(
            "latest_start_at >= earliest_start_at",
            name="ck_request_window_valid_range"
        ),
        CheckConstraint(
            """
            (
                preferred_start_at IS NULL
                AND preferred_end_at IS NULL
            )
            OR
            (
                preferred_start_at IS NOT NULL
                AND preferred_end_at IS NOT NULL
                AND preferred_end_at > preferred_start_at
            )
            """,
            name="ck_request_window_preferred_range"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    request_id: Mapped[int] = mapped_column(
        ForeignKey("maintenance_requests.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    earliest_start_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False
    )

    latest_start_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False
    )

    preferred_start_at: Mapped[datetime | None] = mapped_column(
        DateTime, nullable=True
    )

    preferred_end_at: Mapped[datetime | None] = mapped_column(
        DateTime, nullable=True
    )