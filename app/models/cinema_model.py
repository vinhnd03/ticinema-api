from __future__ import annotations

from sqlalchemy import String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class Cinema(Base, TimestampMixin):
    __tablename__ = "cinemas"
    __table_args__ = (
        UniqueConstraint("name", "address", name="uq_cinemas_name_address"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    address: Mapped[str] = mapped_column(String(255), nullable=False)
    phone: Mapped[str | None] = mapped_column(String(20))

    rooms: Mapped[list["Room"]] = relationship(back_populates="cinema")
