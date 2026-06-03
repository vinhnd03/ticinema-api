from app.models.cinema_model import Cinema
from app.repositories.base_repository import BaseRepository


class CinemaRepository(BaseRepository[Cinema]):
    model = Cinema
