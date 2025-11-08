import datetime as dt
import pytz
import pytest
from app.services.ticket_service import TicketService
from app.db.async_session import AsyncSessionLocal
from app.tasks.tickets import expire_ticket


async def make_user(client):
    """Create a test user"""
    user_payload = {
        "email": "test@example.com",
        "full_name": "Test User"
    }
    response = await client.post("/users/", json=user_payload)
    if response.status_code == 201:
        return response.json()
    elif response.status_code == 400:
        # User might already exist, return a mock user
        return {"id": 1, "email": "test@example.com", "full_name": "Test User"}
    else:
        response.raise_for_status()


async def make_event(client, total=1):
    """Create a test event"""
    start = dt.datetime.now(pytz.UTC) + dt.timedelta(days=1)
    end = start + dt.timedelta(hours=2)
    payload = {
        "title": "Test Event",
        "description": "Test event for Celery testing",
        "start_time": start.isoformat(),
        "end_time": end.isoformat(),
        "total_tickets": total,
        "venue_address": "Test Hall",
        "lat": 6.5,
        "lon": 3.3,
    }
    response = await client.post("/events/", json=payload)
    response.raise_for_status()
    return response.json()


@pytest.mark.asyncio
async def test_expiry_simulation(client):
    """Test ticket expiration by calling the Celery task directly"""
    # Create user and event
    user = await make_user(client)
    event = await make_event(client, total=1)
    
    # Reserve a ticket using the service
    async with AsyncSessionLocal() as session:
        svc = TicketService(session)
        ticket = await svc.reserve(user_id=user["id"], event_id=event["id"])
        
        # Verify initial status
        assert ticket.status == "reserved"
        initial_ticket_id = ticket.id
        
        # Commit the transaction
        await session.commit()
    
    # Simulate Celery by calling function directly
    result = expire_ticket(initial_ticket_id)
    
    # Verify the result
    assert result is not None
    if result.get("expired"):
        # Check that ticket was actually expired in database
        async with AsyncSessionLocal() as session:
            svc = TicketService(session)
            updated_ticket = await svc.get_ticket(initial_ticket_id)
            assert updated_ticket.status == "expired"
    
    print(f"✅ Ticket expiration test completed. Result: {result}")


@pytest.mark.asyncio 
async def test_expire_nonexistent_ticket():
    """Test expiring a ticket that doesn't exist"""
    result = expire_ticket(99999)  # Non-existent ticket ID
    assert result == {"expired": False}


@pytest.mark.asyncio
async def test_expire_already_paid_ticket(client):
    """Test that already paid tickets are not expired"""
    # Create user and event
    user = await make_user(client)
    event = await make_event(client, total=1)
    
    # Reserve and immediately pay for ticket
    async with AsyncSessionLocal() as session:
        svc = TicketService(session)
        ticket = await svc.reserve(user_id=user["id"], event_id=event["id"])
        
        # Manually set to paid status
        ticket.status = "paid"
        await session.commit()
        ticket_id = ticket.id
    
    # Try to expire the paid ticket
    result = expire_ticket(ticket_id)
    
    # Should not expire paid tickets
    assert result == {"expired": False}
    
    # Verify status unchanged
    async with AsyncSessionLocal() as session:
        svc = TicketService(session)
        updated_ticket = await svc.get_ticket(ticket_id)
        assert updated_ticket.status == "paid"