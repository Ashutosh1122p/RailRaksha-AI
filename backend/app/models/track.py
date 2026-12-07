
from sqlalchemy import String, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.database.connection import Base


class Track(Base):
    __tablename__ = "tracks"

    __table_args__ = (
        UniqueConstraint(
            "section_id",
            "track_code",
            name="uq_track_section_code",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    section_id: Mapped[int] = mapped_column(
        ForeignKey("railway_sections.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    track_code: Mapped[str] = mapped_column(
        String(30), nullable=False
    )

    track_type: Mapped[str | None] = mapped_column(
        String(50), nullable=True
    )
