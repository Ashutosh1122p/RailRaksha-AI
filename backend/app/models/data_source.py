from datetime import datetime

from sqlalchemy import String, Text, DateTime
from sqlalchemy.orm import Mapped, mapped_column

from app.database.connection import Base


class DataSource(Base):
    __tablename__ = "data_sources"

    id: Mapped[int] = mapped_column(primary_key=True)

    source_code: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False, index=True
    )

    source_name: Mapped[str] = mapped_column(
        String(200), nullable=False
    )

    source_type: Mapped[str] = mapped_column(
        String(50), nullable=False
    )

    organization_name: Mapped[str | None] = mapped_column(
        String(200), nullable=True
    )

    source_reference: Mapped[str | None] = mapped_column(
        String(500), nullable=True
    )

    authorization_reference: Mapped[str | None] = mapped_column(
        String(300), nullable=True
    )

    description: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    status: Mapped[str] = mapped_column(
        String(20), default="PENDING", nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )