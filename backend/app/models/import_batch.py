from datetime import datetime

from sqlalchemy import (
    String,
    Text,
    DateTime,
    ForeignKey,
    Integer,
    CheckConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.connection import Base


class ImportBatch(Base):
    __tablename__ = "import_batches"

    __table_args__ = (
        CheckConstraint(
            "status IN ('PENDING', 'PROCESSING', 'COMPLETED', 'FAILED')",
            name="ck_import_batch_status"
        ),
        CheckConstraint(
            "total_records >= 0 AND successful_records >= 0 "
            "AND failed_records >= 0",
            name="ck_import_batch_record_counts"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    batch_code: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False, index=True
    )

    data_source_id: Mapped[int] = mapped_column(
        ForeignKey("data_sources.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    file_name: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )

    file_hash: Mapped[str | None] = mapped_column(
        String(128), nullable=True
    )

    status: Mapped[str] = mapped_column(
        String(20), default="PENDING", nullable=False
    )

    total_records: Mapped[int] = mapped_column(
        Integer, default=0, nullable=False
    )

    successful_records: Mapped[int] = mapped_column(
        Integer, default=0, nullable=False
    )

    failed_records: Mapped[int] = mapped_column(
        Integer, default=0, nullable=False
    )

    error_summary: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    started_at: Mapped[datetime | None] = mapped_column(
        DateTime, nullable=True
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime, nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )