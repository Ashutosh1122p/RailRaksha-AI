
from sqlalchemy import String, Integer, Float, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.database.connection import Base


class RailwaySection(Base):
    __tablename__ = "railway_sections"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    division_id: Mapped[int] = mapped_column(
        ForeignKey("railway_divisions.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    section_code: Mapped[str] = mapped_column(
        String(30), unique=True, nullable=False
    )

    from_station_id: Mapped[int] = mapped_column(
        ForeignKey("stations.id"), nullable=False
    )

    to_station_id: Mapped[int] = mapped_column(
        ForeignKey("stations.id"), nullable=False
    )

    distance_km: Mapped[float | None] = mapped_column(
        Float, nullable=True
    )

    track_count: Mapped[int] = mapped_column(
        Integer, default=1
    )

    status: Mapped[str] = mapped_column(
        String(20), default="ACTIVE"
    )
