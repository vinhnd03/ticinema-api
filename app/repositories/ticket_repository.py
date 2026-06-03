from app.models.ticket_model import Ticket
from app.repositories.base_repository import BaseRepository


class TicketRepository(BaseRepository[Ticket]):
    model = Ticket
