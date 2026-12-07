
from sqlalchemy import String, Boolean
from sqlalchemy.orm import Mapped, mapped_column

from app.database.connection import Base


class Train(Base):
    __tablename__ = "trains"

    id: Mapped[int] = mapped_column(primary_key=True)

    train_number: Mapped[str] = mapped_column(
        String(20),
        unique=True,
        nullable=False,
        index=True
    )

    train_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    train_category: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )
