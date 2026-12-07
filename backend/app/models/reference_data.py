
from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.database.connection import Base


class RailwayZone(Base):
    __tablename__ = "railway_zones"

    id: Mapped[int] = mapped_column(primary_key=True)
    zone_code: Mapped[str] = mapped_column(
        String(20), unique=True, nullable=False
    )
    zone_name: Mapped[str] = mapped_column(
        String(120), nullable=False
    )


class RailwayDivision(Base):
    __tablename__ = "railway_divisions"

    id: Mapped[int] = mapped_column(primary_key=True)

    zone_id: Mapped[int] = mapped_column(
        ForeignKey("railway_zones.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    division_code: Mapped[str] = mapped_column(
        String(20), unique=True, nullable=False
    )

    division_name: Mapped[str] = mapped_column(
        String(120), nullable=False
    )
