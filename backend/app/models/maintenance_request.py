from datetime import datetime

from sqlalchemy import (
    String, Text, Integer, DateTime, CheckConstraint
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.connection import Base


class MaintenanceRequest(Base):
    __tablename__ = "maintenance_requests"

    __table_args__ = (
        CheckConstraint(
            "required_duration_minutes > 0",
            name="ck_maintenance_positive_duration"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    request_code: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False, index=True
    )

    department_code: Mapped[str] = mapped_column(
        String(20), nullable=False, index=True
    )

    work_category: Mapped[str] = mapped_column(
        String(50), nullable=False
    )

    description: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    priority_code: Mapped[str | None] = mapped_column(
        String(30), nullable=True
    )

    required_duration_minutes: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(20), default="DRAFT", nullable=False
    )

    source_reference: Mapped[str | None] = mapped_column(
        String(150), nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )