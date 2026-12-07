
from datetime import datetime

from sqlalchemy import String, Text, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.database.connection import Base


class SafetyRuleset(Base):
    __tablename__ = "safety_rulesets"

    id: Mapped[int] = mapped_column(primary_key=True)

    ruleset_code: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False, index=True
    )

    division_id: Mapped[int] = mapped_column(
        ForeignKey("railway_divisions.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    version: Mapped[str] = mapped_column(
        String(30), nullable=False
    )

    source_name: Mapped[str] = mapped_column(
        String(200), nullable=False
    )

    source_reference: Mapped[str | None] = mapped_column(
        String(300), nullable=True
    )

    rules_content: Mapped[str] = mapped_column(
        Text, nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(20), default="DRAFT", nullable=False
    )

    effective_from: Mapped[datetime | None] = mapped_column(
        DateTime, nullable=True
    )

    effective_to: Mapped[datetime | None] = mapped_column(
        DateTime, nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )
