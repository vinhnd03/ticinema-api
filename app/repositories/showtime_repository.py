from app.models.showtime_model import Showtime
from app.repositories.base_repository import BaseRepository


class ShowtimeRepository(BaseRepository[Showtime]):
    model = Showtime
