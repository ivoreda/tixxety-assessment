from celery import shared_task
from ..db.sync_session import SyncSessionLocal
from ..models.ticket import Ticket


@shared_task(name="tasks.expire_ticket")
def expire_ticket(ticket_id: int) -> dict:
    # use a sync session for Celery and perform commit inside the context manager
    with SyncSessionLocal() as session:  # sync session for Celery
        ticket: Ticket | None = session.get(Ticket, ticket_id)
        if ticket and ticket.status == "reserved":
            ticket.status = "expired"
            session.commit()
            return {"expired": True}
    return {"expired": False}
