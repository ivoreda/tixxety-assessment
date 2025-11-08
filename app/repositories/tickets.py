from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from ..models.ticket import Ticket


class TicketRepository:
def __init__(self, session: AsyncSession):
self.session = session


async def create_reserved(self, user_id: int, event_id: int) -> Ticket:
ticket = Ticket(user_id=user_id, event_id=event_id, status='reserved')
self.session.add(ticket)
await self.session.flush()
return ticket


async def get(self, ticket_id: int) -> Ticket | None:
return (await self.session.execute(select(Ticket).where(Ticket.id == ticket_id))).scalar_one_or_none()


async def mark_paid(self, ticket_id: int) -> bool:
res = await self.session.execute(
update(Ticket).where(Ticket.id == ticket_id, Ticket.status == 'reserved').values(status='paid').returning(Ticket.id)
)
return res.scalar_one_or_none() is not None


async def expire(self, ticket_id: int) -> bool:
res = await self.session.execute(
update(Ticket).where(Ticket.id == ticket_id, Ticket.status == 'reserved').values(status='expired').returning(Ticket.id)
)
return res.scalar_one_or_none() is not None


async def count_active_for_event(self, event_id: int) -> int:
from sqlalchemy import func
res = await self.session.execute(
select(func.count()).select_from(Ticket).where(Ticket.event_id == event_id, Ticket.status.in_(['reserved','paid']))
)
return int(res.scalar_one())