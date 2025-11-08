from sqlalchemy.ext.asyncio import AsyncSession
from ..repositories.events import EventRepository


class EventService:
def __init__(self, session: AsyncSession):
self.repo = EventRepository(session)


async def create(self, payload):
return await self.repo.create(payload)


async def list(self):
return await self.repo.list()


async def near(self, lat: float, lon: float, radius_km: float = 50.0, limit: int = 20):
return await self.repo.near(lat, lon, radius_km, limit)