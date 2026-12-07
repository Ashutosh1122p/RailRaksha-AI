from datetime import datetime

from sqlalchemy import (
    String,
    Text,
    DateTime,
    ForeignKey,
    CheckConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.connection import Base


class BlockApproval(Base):
    __tablename__ = "block_approvals"

    __table_args__ = (
        CheckConstraint(
            "decision IN ('APPROVED', 'REJECTED')",
            name="ck_block_approval_decision"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    proposed_block_id: Mapped[int] = mapped_column(
        ForeignKey("proposed_blocks.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    safety_validation_result_id: Mapped[int] = mapped_column(
        ForeignKey(
            "safety_validation_results.id",
            ondelete="RESTRICT"
        ),
        nullable=False,
        index=True
    )

    officer_reference: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    decision: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    comments: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    decided_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )