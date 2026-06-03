from app.models.room_model import Room
from app.repositories.base_repository import BaseRepository


class RoomRepository(BaseRepository[Room]):
    model = Room
