from __future__ import annotations

from datetime import datetime

from sqlalchemy import Enum as SAEnum, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin
from app.configs.enums import ShowtimeStatus


class Showtime(Base, TimestampMixin):
    __tablename__ = "showtimes"
    __table_args__ = (
        UniqueConstraint("room_id", "start_time", name="uq_showtimes_room_start_time"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    start_time: Mapped[datetime] = mapped_column(nullable=False, index=True)
    end_time: Mapped[datetime] = mapped_column(nullable=False)
    status: Mapped[ShowtimeStatus] = mapped_column(
        SAEnum(ShowtimeStatus, name="showtime_status"),
        nullable=False,
        default=ShowtimeStatus.ACTIVE,
    )
    movie_id: Mapped[int] = mapped_column(ForeignKey("movies.id"), nullable=False)
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.id"), nullable=False)

    movie: Mapped["Movie"] = relationship(back_populates="showtimes")
    room: Mapped["Room"] = relationship(back_populates="showtimes")
    showtime_seats: Mapped[list["ShowtimeSeat"]] = relationship(back_populates="showtime")
