#!/usr/bin/env python3
"""
Manual test script for ticket expiration functionality
Run this after your Docker containers are up and running.
"""
import requests
import time
import json
from datetime import datetime, timedelta
import pytz

BASE_URL = "http://localhost:8000"

def create_user():
    """Create a test user"""
    user_data = {
        "email": "test@example.com",
        "full_name": "Test User"
    }
    response = requests.post(f"{BASE_URL}/users/", json=user_data)
    if response.status_code == 201:
        print(f"✅ User created: {response.json()}")
        return response.json()
    elif response.status_code == 400 and "already exists" in response.text:
        # User already exists, get existing user
        print("📝 User already exists, using existing user")
        return {"id": 1, "email": "test@example.com"}  # Assume ID 1 for simplicity
    else:
        print(f"❌ Failed to create user: {response.status_code} - {response.text}")
        return None

def create_event():
    """Create a test event"""
    start_time = datetime.now(pytz.UTC) + timedelta(days=1)
    end_time = start_time + timedelta(hours=2)
    
    event_data = {
        "title": "Test Concert",
        "description": "A test event for Celery testing",
        "start_time": start_time.isoformat(),
        "end_time": end_time.isoformat(),
        "total_tickets": 10,
        "venue_address": "Test Venue, 123 Test St",
        "lat": 40.7128,
        "lon": -74.0060
    }
    
    response = requests.post(f"{BASE_URL}/events/", json=event_data)
    if response.status_code == 201:
        print(f"✅ Event created: {response.json()}")
        return response.json()
    else:
        print(f"❌ Failed to create event: {response.status_code} - {response.text}")
        return None

def reserve_ticket(user_id, event_id):
    """Reserve a ticket"""
    response = requests.post(f"{BASE_URL}/tickets/reserve", json={
        "user_id": user_id,
        "event_id": event_id
    })
    if response.status_code == 201:
        print(f"✅ Ticket reserved: {response.json()}")
        return response.json()
    else:
        print(f"❌ Failed to reserve ticket: {response.status_code} - {response.text}")
        return None

def get_ticket_status(ticket_id):
    """Get ticket status"""
    response = requests.get(f"{BASE_URL}/tickets/{ticket_id}")
    if response.status_code == 200:
        return response.json()
    else:
        print(f"❌ Failed to get ticket: {response.status_code} - {response.text}")
        return None

def test_manual_expiry():
    """Test the ticket expiration manually"""
    print("🚀 Starting manual ticket expiration test...")
    
    # Step 1: Create user
    print("\n1️⃣ Creating user...")
    user = create_user()
    if not user:
        return
    
    # Step 2: Create event
    print("\n2️⃣ Creating event...")
    event = create_event()
    if not event:
        return
    
    # Step 3: Reserve ticket
    print("\n3️⃣ Reserving ticket...")
    ticket = reserve_ticket(user["id"], event["id"])
    if not ticket:
        return
    
    # Step 4: Check initial status
    print("\n4️⃣ Checking initial ticket status...")
    ticket_status = get_ticket_status(ticket["id"])
    print(f"Initial status: {ticket_status['status']}")
    
    # Step 5: Manually trigger expiration (simulate Celery task)
    print(f"\n5️⃣ Manually triggering ticket expiration for ticket ID {ticket['id']}...")
    
    # This would normally be done by Celery, but we'll call it directly for testing
    import sys
    import os
    sys.path.append('/code')  # Add the app path when running in Docker
    
    try:
        from app.tasks.tickets import expire_ticket
        result = expire_ticket(ticket["id"])
        print(f"Expiration result: {result}")
    except ImportError:
        print("⚠️  Cannot import task directly. Testing via API endpoints instead...")
        # Alternative: trigger via API if there's an admin endpoint
        pass
    
    # Step 6: Check final status
    print("\n6️⃣ Checking final ticket status...")
    time.sleep(1)  # Give it a moment
    final_status = get_ticket_status(ticket["id"])
    print(f"Final status: {final_status['status']}")
    
    if final_status['status'] == 'expired':
        print("✅ SUCCESS: Ticket expiration works correctly!")
    else:
        print(f"❌ FAILED: Expected 'expired', got '{final_status['status']}'")

def test_celery_integration():
    """Test Celery task queue integration"""
    print("\n🔄 Testing Celery integration...")
    
    # This requires the Celery worker to be running
    try:
        from celery import Celery
        from app.tasks.tickets import expire_ticket
        
        # Create a test ticket first
        user = create_user()
        event = create_event()
        ticket = reserve_ticket(user["id"], event["id"])
        
        if ticket:
            print(f"🎯 Sending expire task to Celery for ticket {ticket['id']}...")
            
            # Send task to Celery
            result = expire_ticket.delay(ticket["id"])
            
            print(f"Task ID: {result.id}")
            print("Waiting for task completion...")
            
            # Wait for result
            final_result = result.get(timeout=10)
            print(f"Celery result: {final_result}")
            
            # Check ticket status
            final_status = get_ticket_status(ticket["id"])
            print(f"Final ticket status: {final_status['status']}")
            
    except ImportError:
        print("⚠️  Cannot test Celery integration from outside Docker container")

if __name__ == "__main__":
    print("🧪 Tixxety Ticket Expiration Test Suite")
    print("=" * 50)
    
    # Test API connectivity first
    try:
        response = requests.get(f"{BASE_URL}/", timeout=5)
        print(f"✅ API is accessible at {BASE_URL}")
    except requests.exceptions.ConnectionError:
        print(f"❌ Cannot connect to API at {BASE_URL}")
        print("Make sure your Docker containers are running: docker compose up")
        exit(1)
    
    # Run manual test
    test_manual_expiry()
    
    print("\n" + "=" * 50)
    print("🏁 Test completed!")
