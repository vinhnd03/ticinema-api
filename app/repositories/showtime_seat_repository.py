from app.models.showtime_seat_model import ShowtimeSeat
from app.repositories.base_repository import BaseRepository


class ShowtimeSeatRepository(BaseRepository[ShowtimeSeat]):
    model = ShowtimeSeat
