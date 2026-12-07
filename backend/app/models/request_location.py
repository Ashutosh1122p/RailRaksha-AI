from sqlalchemy import (
    ForeignKey, Numeric, CheckConstraint
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.connection import Base


class RequestLocation(Base):
    __tablename__ = "request_locations"

    __table_args__ = (
        CheckConstraint(
            """
            (start_chainage_m IS NULL AND end_chainage_m IS NULL)
            OR
            (
                start_chainage_m IS NOT NULL
                AND end_chainage_m IS NOT NULL
                AND end_chainage_m >= start_chainage_m
            )
            """,
            name="ck_request_location_chainage"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    request_id: Mapped[int] = mapped_column(
        ForeignKey("maintenance_requests.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    section_id: Mapped[int] = mapped_column(
        ForeignKey("railway_sections.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    track_id: Mapped[int | None] = mapped_column(
        ForeignKey("tracks.id", ondelete="RESTRICT"),
        nullable=True,
        index=True
    )

    start_chainage_m: Mapped[float | None] = mapped_column(
        Numeric(10, 2), nullable=True
    )

    end_chainage_m: Mapped[float | None] = mapped_column(
        Numeric(10, 2), nullable=True
    )