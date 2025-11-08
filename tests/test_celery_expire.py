import datetime as dt
import pytz
import asyncio
from app.services.ticket_service import TicketService
from app.db.async_session import AsyncSessionLocal
from app.tasks.tickets import expire_ticket


async def make_event(client, total=1):
start = dt.datetime.now(pytz.UTC) + dt.timedelta(days=1)
end = start + dt.timedelta(hours=2)
payload = {
"title": "Play",
"description": "",
"start_time": start.isoformat(),
"end_time": end.isoformat(),
"total_tickets": total,
"venue_address": "Hall",
"lat": 6.5,
"lon": 3.3,
}
return (await client.post("/events/", json=payload)).json()


async def test_expiry_simulation(client):
event = await make_event(client, total=1)
# reserve
async with AsyncSessionLocal() as s:
svc = TicketService(s)
t = await svc.reserve(user_id=1, event_id=event["id"])
# simulate celery by calling function directly
expire_ticket(t.id)
# reload
await s.refresh(t)
assert t.status in {"expired", "paid"}