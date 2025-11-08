import datetime as dt
import pytz


async def test_create_and_list_events(client):
start = dt.datetime.now(pytz.UTC) + dt.timedelta(days=1)
end = start + dt.timedelta(hours=2)
payload = {
"title": "Concert",
"description": "Nice show",
"start_time": start.isoformat(),
"end_time": end.isoformat(),
"total_tickets": 2,
"venue_address": "Arena",
"lat": 6.5244,
"lon": 3.3792,
}
r = await client.post("/events/", json=payload)
assert r.status_code == 200


r2 = await client.get("/events/")
assert r2.status_code == 200
assert len(r2.json()) >= 1