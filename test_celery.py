#!/usr/bin/env python3
"""
Test Celery task execution directly
Run this inside the Docker container to test Celery tasks
"""

import os
import sys
import django
from datetime import datetime, timedelta
import pytz

# Add the app directory to Python path
sys.path.append('/code')

def test_celery_task():
    """Test the Celery expire_ticket task directly"""
    
    try:
        from app.tasks.tickets import expire_ticket
        from app.db.sync_session import SyncSessionLocal
        from app.models.ticket import Ticket
        from app.models.event import Event
        from app.models.user import User
        
        print("🧪 Testing Celery task directly...")
        
        # Create test data
        with SyncSessionLocal() as session:
            # Check if we have any existing tickets to test with
            existing_ticket = session.query(Ticket).filter(Ticket.status == 'reserved').first()
            
            if existing_ticket:
                ticket_id = existing_ticket.id
                print(f"Found existing reserved ticket: {ticket_id}")
                
                # Test the expiration task
                print(f"🎯 Testing expire_ticket({ticket_id})")
                result = expire_ticket(ticket_id)
                print(f"📋 Result: {result}")
                
                # Check the updated status
                session.refresh(existing_ticket)
                print(f"📊 Updated ticket status: {existing_ticket.status}")
                
                if result.get("expired") and existing_ticket.status == "expired":
                    print("✅ SUCCESS: Ticket expiration works!")
                elif not result.get("expired") and existing_ticket.status != "reserved":
                    print("✅ SUCCESS: Ticket was already processed!")
                else:
                    print("❌ FAILURE: Unexpected result")
                    
            else:
                print("ℹ️  No reserved tickets found to test with")
                print("Creating a test ticket...")
                
                # Create minimal test data
                user = session.query(User).first()
                event = session.query(Event).first()
                
                if not user:
                    user = User(email="test@example.com", full_name="Test User")
                    session.add(user)
                    session.commit()
                
                if not event:
                    start_time = datetime.now(pytz.UTC) + timedelta(days=1)
                    end_time = start_time + timedelta(hours=2)
                    event = Event(
                        title="Test Event",
                        description="Test",
                        start_time=start_time,
                        end_time=end_time,
                        total_tickets=10,
                        venue_address="Test Venue",
                        lat=0.0,
                        lon=0.0
                    )
                    session.add(event)
                    session.commit()
                
                # Create test ticket
                ticket = Ticket(
                    user_id=user.id,
                    event_id=event.id,
                    status="reserved"
                )
                session.add(ticket)
                session.commit()
                
                print(f"Created test ticket: {ticket.id}")
                
                # Test expiration
                result = expire_ticket(ticket.id)
                print(f"📋 Result: {result}")
                
                session.refresh(ticket)
                print(f"📊 Final ticket status: {ticket.status}")
                
                if result.get("expired") and ticket.status == "expired":
                    print("✅ SUCCESS: Ticket expiration works!")
                else:
                    print("❌ FAILURE: Ticket was not expired as expected")
                    
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Make sure you're running this inside the Docker container")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()


def test_celery_worker_connection():
    """Test connection to Celery broker"""
    try:
        from app.celery_app import celery_app
        
        print("🔄 Testing Celery broker connection...")
        
        # Test broker connection
        inspect = celery_app.control.inspect()
        stats = inspect.stats()
        
        if stats:
            print("✅ Celery workers are active:")
            for worker, stat in stats.items():
                print(f"  - {worker}: {stat.get('total', 'N/A')} tasks processed")
        else:
            print("⚠️  No active Celery workers found")
            
        # Test sending a task
        print("📤 Testing task dispatch...")
        from app.tasks.tickets import expire_ticket
        
        # Send async task (if workers are running)
        result = expire_ticket.delay(99999)  # Non-existent ticket
        print(f"Task ID: {result.id}")
        
        try:
            task_result = result.get(timeout=5)
            print(f"✅ Task completed: {task_result}")
        except Exception as e:
            print(f"⏰ Task timeout or error: {e}")
            
    except Exception as e:
        print(f"❌ Celery test failed: {e}")


if __name__ == "__main__":
    print("🧪 Celery Task Test Suite")
    print("=" * 40)
    
    print("\n1️⃣ Testing task function directly...")
    test_celery_task()
    
    print("\n2️⃣ Testing Celery worker integration...")
    test_celery_worker_connection()
    
    print("\n🏁 Tests completed!")
