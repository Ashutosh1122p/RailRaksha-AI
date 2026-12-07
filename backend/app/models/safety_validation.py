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


class SafetyValidationResult(Base):
    __tablename__ = "safety_validation_results"

    __table_args__ = (
        CheckConstraint(
            "validation_status IN ('PASSED', 'FAILED', 'WARNING')",
            name="ck_safety_validation_status"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    optimization_run_id: Mapped[int] = mapped_column(
        ForeignKey("optimization_runs.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    proposed_block_id: Mapped[int] = mapped_column(
        ForeignKey("proposed_blocks.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    safety_ruleset_id: Mapped[int] = mapped_column(
        ForeignKey("safety_rulesets.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    validation_status: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    validator_version: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    check_summary: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    failure_details: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    validated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )