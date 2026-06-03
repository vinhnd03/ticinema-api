from __future__ import annotations

from decimal import Decimal

from sqlalchemy import Enum as SAEnum, ForeignKey, Numeric, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin
from app.configs.enums import BookingStatus


class ShowtimeSeat(Base, TimestampMixin):
    __tablename__ = "showtime_seats"
    __table_args__ = (
        UniqueConstraint("showtime_id", "seat_id", name="uq_showtime_seats_showtime_seat"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    booking_status: Mapped[BookingStatus] = mapped_column(
        SAEnum(BookingStatus, name="booking_status"),
        nullable=False,
        default=BookingStatus.AVAILABLE,
    )
    price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    seat_id: Mapped[int] = mapped_column(ForeignKey("seats.id"), nullable=False)
    showtime_id: Mapped[int] = mapped_column(ForeignKey("showtimes.id"), nullable=False)

    seat: Mapped["Seat"] = relationship(back_populates="showtime_seats")
    showtime: Mapped["Showtime"] = relationship(back_populates="showtime_seats")
    seat_hold: Mapped["SeatHold | None"] = relationship(back_populates="showtime_seat")
    ticket: Mapped["Ticket | None"] = relationship(back_populates="showtime_seat")
