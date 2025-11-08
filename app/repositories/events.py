from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from ..models.event import Event
from ..models.ticket import Ticket


class EventRepository:
def __init__(self, session: AsyncSession):
self.session = session


async def create(self, data) -> Event:
event = Event(
title=data.title,
description=data.description,
start_time=data.start_time,
end_time=data.end_time,
total_tickets=data.total_tickets,
venue_address=data.venue_address,
venue_location=Event.point(data.lat, data.lon),
)
self.session.add(event)
await self.session.flush()
return event


async def list(self) -> list[Event]:
return list((await self.session.execute(select(Event))).scalars())


async def get(self, event_id: int) -> Event | None:
return (await self.session.execute(select(Event).where(Event.id == event_id))).scalar_one_or_none()


async def available_slots(self, event_id: int) -> int:
# active reservations are reserved or paid that are not expired
q = select(func.count()).select_from(Ticket).where(
and_(Ticket.event_id == event_id, Ticket.status.in_(["reserved", "paid"]))
)
active = (await self.session.execute(q)).scalar_one()
total = (await self.session.execute(select(Event.total_tickets).where(Event.id == event_id))).scalar_one()
return total - int(active)


async def near(self, lat: float, lon: float, radius_km: float = 50.0, limit: int = 20) -> list[Event]:
# ST_DWithin with geography uses meters
q = (
select(Event)
.where(func.ST_DWithin(Event.venue_location, Event.point(lat, lon), radius_km * 1000))
.order_by(func.ST_Distance(Event.venue_location, Event.point(lat, lon)))
.limit(limit)
)
return list((await self.session.execute(q)).scalars())