from app.models.movie_category_model import MovieCategory
from app.repositories.base_repository import BaseRepository


class MovieCategoryRepository(BaseRepository[MovieCategory]):
    model = MovieCategory
