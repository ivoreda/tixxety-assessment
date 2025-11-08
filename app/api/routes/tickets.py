from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from ...schemas.ticket import TicketReserve, TicketOut
from ...services.ticket_service import TicketService
from ...api.deps import get_db


router = APIRouter(prefix="/tickets", tags=["tickets"])


@router.post("/", response_model=TicketOut)
async def reserve_ticket(payload: TicketReserve, db: AsyncSession = Depends(get_db)):
    svc = TicketService(db)
    try:
        ticket = await svc.reserve(payload.user_id, payload.event_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return ticket


@router.post("/{ticket_id}/pay")
async def pay_ticket(ticket_id: int, db: AsyncSession = Depends(get_db)):
    svc = TicketService(db)
    ok = await svc.pay(ticket_id)
    if not ok:
        raise HTTPException(status_code=400, detail="Ticket cannot be paid")
    return {"status": "paid"}
