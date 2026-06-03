from __future__ import annotations

from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class Room(Base, TimestampMixin):
    __tablename__ = "rooms"
    __table_args__ = (
        UniqueConstraint("cinema_id", "name", name="uq_rooms_cinema_name"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    cinema_id: Mapped[int] = mapped_column(ForeignKey("cinemas.id"), nullable=False)

    cinema: Mapped["Cinema"] = relationship(back_populates="rooms")
    seats: Mapped[list["Seat"]] = relationship(back_populates="room")
    showtimes: Mapped[list["Showtime"]] = relationship(back_populates="room")
