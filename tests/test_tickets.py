import datetime as dt
import pytz


async def create_event(client, total=1):
start = dt.datetime.now(pytz.UTC) + dt.timedelta(days=1)
end = start + dt.timedelta(hours=2)
payload = {
"title": "Show",
"description": "",
"start_time": start.isoformat(),
"end_time": end.isoformat(),
"total_tickets": total,
"venue_address": "Hall",
"lat": 6.5,
"lon": 3.3,
}
return (await client.post("/events/", json=payload)).json()


async def test_reserve_and_pay_ticket(client):
event = await create_event(client, total=1)
# user 1 reserves
r = await client.post("/tickets/", json={"user_id": 1, "event_id": event["id"]})
assert r.status_code == 200
ticket = r.json()


# paying should succeed
r2 = await client.post(f"/tickets/{ticket['id']}/pay")
assert r2.status_code == 200


async def test_sold_out_logic(client):
event = await create_event(client, total=1)
r1 = await client.post("/tickets/", json={"user_id": 1, "event_id": event["id"]})
assert r1.status_code == 200
r2 = await client.post("/tickets/", json={"user_id": 2, "event_id": event["id"]})
assert r2.status_code == 400