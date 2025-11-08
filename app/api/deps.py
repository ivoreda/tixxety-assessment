from fastapi import Depends
from ..db.async_session import get_async_session
from sqlalchemy.ext.asyncio import AsyncSession


async def get_db(session: AsyncSession = Depends(get_async_session)):
    return session