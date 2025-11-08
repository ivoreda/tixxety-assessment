from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from ..models.user import User


class UserRepository:
def __init__(self, session: AsyncSession):
self.session = session


async def get(self, user_id: int) -> User | None:
return (await self.session.execute(select(User).where(User.id == user_id))).scalar_one_or_none()


async def create(self, name: str, email: str, lat: float | None, lon: float | None) -> User:
user = User(name=name, email=email)
if lat is not None and lon is not None:
user.location = User.point(lat, lon)
self.session.add(user)
await self.session.flush()
return user