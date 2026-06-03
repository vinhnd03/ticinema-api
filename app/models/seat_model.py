from __future__ import annotations

from sqlalchemy import Enum as SAEnum, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin
from app.configs.enums import SeatStatus, SeatType


class Seat(Base, TimestampMixin):
    __tablename__ = "seats"
    __table_args__ = (
        UniqueConstraint("room_id", "row_label", "seat_number", name="uq_seats_room_position"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    row_label: Mapped[str] = mapped_column(String(5), nullable=False)
    seat_number: Mapped[int] = mapped_column(nullable=False)
    seat_type: Mapped[SeatType] = mapped_column(
        SAEnum(SeatType, name="seat_type"),
        nullable=False,
        default=SeatType.STANDARD,
    )
    seat_status: Mapped[SeatStatus] = mapped_column(
        SAEnum(SeatStatus, name="seat_status"),
        nullable=False,
        default=SeatStatus.ACTIVE,
    )
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.id"), nullable=False)

    room: Mapped["Room"] = relationship(back_populates="seats")
    showtime_seats: Mapped[list["ShowtimeSeat"]] = relationship(back_populates="seat")
