from __future__ import annotations

from datetime import datetime

from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class SeatHold(Base, TimestampMixin):
    __tablename__ = "seat_holds"
    __table_args__ = (
        UniqueConstraint("showtime_seat_id", name="uq_seat_holds_showtime_seat"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    showtime_seat_id: Mapped[int] = mapped_column(
        ForeignKey("showtime_seats.id"),
        nullable=False,
    )
    expire_at: Mapped[datetime] = mapped_column(nullable=False, index=True)

    user: Mapped["User"] = relationship(back_populates="seat_holds")
    showtime_seat: Mapped["ShowtimeSeat"] = relationship(back_populates="seat_hold")
