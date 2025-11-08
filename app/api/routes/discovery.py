from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from ...api.deps import get_db
from ...services.event_service import EventService
from ...schemas.event import EventOut


router = APIRouter(tags=["discovery"])


@router.get("/for-you/", response_model=list[EventOut])
async def for_you(lat: float = Query(..., ge=-90, le=90), lon: float = Query(..., ge=-180, le=180), radius_km: float = Query(50.0, gt=0, le=500), db: AsyncSession = Depends(get_db)):
    svc = EventService(db)
    events = await svc.near(lat, lon, radius_km=radius_km)
    if events is None:
        raise HTTPException(status_code=404, detail="No events near you")
    return events