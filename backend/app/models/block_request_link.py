
from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.database.connection import Base


class BlockRequestLink(Base):
    __tablename__ = "block_request_links"

    __table_args__ = (
        UniqueConstraint(
            "proposed_block_id",
            "maintenance_request_id",
            name="uq_block_request_link",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    proposed_block_id: Mapped[int] = mapped_column(
        ForeignKey("proposed_blocks.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    maintenance_request_id: Mapped[int] = mapped_column(
        ForeignKey("maintenance_requests.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
