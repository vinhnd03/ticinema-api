from app.models.seat_hold_model import SeatHold
from app.repositories.base_repository import BaseRepository


class SeatHoldRepository(BaseRepository[SeatHold]):
    model = SeatHold
