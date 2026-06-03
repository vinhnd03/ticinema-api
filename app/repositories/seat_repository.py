from app.models.seat_model import Seat
from app.repositories.base_repository import BaseRepository


class SeatRepository(BaseRepository[Seat]):
    model = Seat
