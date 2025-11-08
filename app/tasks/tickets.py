from celery import shared_task
from sqlalchemy.orm import Session
from ..db.sync_session import SyncSessionLocal
from ..models.ticket import Ticket


@shared_task(name="tasks.expire_ticket")
def expire_ticket(ticket_id: int) -> dict:
with SyncSessionLocal() as session: # sync session for Celery
ticket: Ticket | None = session.get(Ticket, ticket_id)
if ticket and ticket.status == 'reserved':
ticket.status = 'expired'
session.commit()
return {"expired": True}
return {"expired": False}