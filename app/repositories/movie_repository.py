from app.models.movie_model import Movie
from app.repositories.base_repository import BaseRepository


class MovieRepository(BaseRepository[Movie]):
    model = Movie
