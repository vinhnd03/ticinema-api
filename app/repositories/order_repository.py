from app.models.order_model import Order
from app.repositories.base_repository import BaseRepository


class OrderRepository(BaseRepository[Order]):
    model = Order
