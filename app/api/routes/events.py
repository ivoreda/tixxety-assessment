from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from ...schemas.event import EventCreate, EventOut
from ...services.event_service import EventService
from ...api.deps import get_db


router = APIRouter(prefix="/events", tags=["events"])


@router.post("/", response_model=EventOut)
async def create_event(payload: EventCreate, db: AsyncSession = Depends(get_db)):
    svc = EventService(db)
    event = await svc.create(payload)
    return event


@router.get("/", response_model=list[EventOut])
async def list_events(db: AsyncSession = Depends(get_db)):
    svc = EventService(db)
    return await svc.list()
