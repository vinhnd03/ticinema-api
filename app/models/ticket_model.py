from __future__ import annotations

from sqlalchemy import Enum as SAEnum, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin
from app.configs.enums import TicketStatus


class Ticket(Base, TimestampMixin):
    __tablename__ = "tickets"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    ticket_status: Mapped[TicketStatus] = mapped_column(
        SAEnum(TicketStatus, name="ticket_status"),
        nullable=False,
        default=TicketStatus.RESERVED,
    )
    showtime_seat_id: Mapped[int] = mapped_column(
        ForeignKey("showtime_seats.id"),
        nullable=False,
        unique=True,
    )
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"), nullable=False, index=True)

    showtime_seat: Mapped["ShowtimeSeat"] = relationship(back_populates="ticket")
    order: Mapped["Order"] = relationship(back_populates="tickets")
