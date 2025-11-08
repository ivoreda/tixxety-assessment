from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from ..repositories.events import EventRepository
from ..repositories.tickets import TicketRepository
from ..models.event import Event
from ..celery_app import celery_app
from ..core.config import settings


class TicketService:
def __init__(self, session: AsyncSession):
self.session = session
self.events = EventRepository(session)
self.tickets = TicketRepository(session)


async def reserve(self, user_id: int, event_id: int):
# optimistic but consistent availability check
available = await self.events.available_slots(event_id)
if available <= 0:
raise ValueError("Event is sold out")
ticket = await self.tickets.create_reserved(user_id, event_id)
await self.session.commit()
# schedule expiry with Celery, countdown from env
celery_app.send_task("tasks.expire_ticket", args=[ticket.id], countdown=settings.ticket_reserve_ttl)
return ticket


async def pay(self, ticket_id: int) -> bool:
ok = await self.tickets.mark_paid(ticket_id)
await self.session.commit()
return ok


async def expire(self, ticket_id: int) -> bool:
ok = await self.tickets.expire(ticket_id)
await self.session.commit()
return ok