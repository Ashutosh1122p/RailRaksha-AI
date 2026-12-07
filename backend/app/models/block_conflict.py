
from datetime import datetime

from sqlalchemy import (
    String,
    ForeignKey,
    DateTime,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.connection import Base


class BlockConflict(Base):
    __tablename__ = "block_conflicts"

    id: Mapped[int] = mapped_column(primary_key=True)

    optimization_run_id: Mapped[int] = mapped_column(
        ForeignKey("optimization_runs.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    proposed_block_id: Mapped[int | None] = mapped_column(
        ForeignKey("proposed_blocks.id", ondelete="RESTRICT"),
        nullable=True,
        index=True,
    )

    conflict_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    severity: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    detected_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )
