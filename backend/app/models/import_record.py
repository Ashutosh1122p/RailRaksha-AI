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


class ImportRecord(Base):
    __tablename__ = "import_records"

    __table_args__ = (
        CheckConstraint(
            "status IN ('PENDING', 'IMPORTED', 'REJECTED')",
            name="ck_import_record_status"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    import_batch_id: Mapped[int] = mapped_column(
        ForeignKey("import_batches.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    record_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    source_record_id: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True
    )

    target_record_id: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    status: Mapped[str] = mapped_column(
        String(20),
        default="PENDING",
        nullable=False
    )

    error_message: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    processed_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )