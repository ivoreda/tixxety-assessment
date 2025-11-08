# Testing Guide for Tixxety Ticket Expiration

This document explains how to test that the Celery ticket expiration system works correctly.

## Prerequisites

1. Ensure Docker containers are running:
   ```bash
   docker compose up
   ```

2. Verify all containers are healthy:
   ```bash
   docker compose ps
   ```

## Testing Methods

### Method 1: Unit Tests with pytest (Recommended)

Run the pytest suite to test the expiration logic:

```bash
# From your project root directory
docker compose exec api pytest tests/test_celery_expire.py -v
```

Or run all tests:
```bash
docker compose exec api pytest tests/ -v
```

### Method 2: Manual API Testing

Run the manual test script:

```bash
# Make sure containers are running first
docker compose up -d

# Run the manual test (from project root)
python test_expiry.py
```

This will:
- Create a test user
- Create a test event  
- Reserve a ticket
- Trigger expiration
- Verify the status changed

### Method 3: Direct Celery Task Testing

Test the Celery task directly inside the container:

```bash
# Execute inside the API container
docker compose exec api python /code/test_celery.py
```

This tests:
- Direct task execution
- Celery worker connectivity
- Database operations

### Method 4: Interactive Testing

Test via Docker container shell:

```bash
# Open shell in the API container
docker compose exec api bash

# Inside the container, start Python
python

# Test the task directly
>>> from app.tasks.tickets import expire_ticket
>>> result = expire_ticket(1)  # Replace 1 with actual ticket ID
>>> print(result)
```

### Method 5: Monitor Celery Workers

Check Celery worker logs to see task execution:

```bash
# Watch worker logs
docker compose logs -f worker

# Watch beat scheduler logs  
docker compose logs -f beat
```

## Creating Test Data

### Via API Endpoints

1. **Create a User:**
```bash
curl -X POST "http://localhost:8000/users/" \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "full_name": "Test User"}'
```

2. **Create an Event:**
```bash
curl -X POST "http://localhost:8000/events/" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test Concert", 
    "description": "Test event",
    "start_time": "2025-11-10T20:00:00Z",
    "end_time": "2025-11-10T23:00:00Z", 
    "total_tickets": 100,
    "venue_address": "Test Venue",
    "lat": 40.7128,
    "lon": -74.0060
  }'
```

3. **Reserve a Ticket:**
```bash
curl -X POST "http://localhost:8000/tickets/reserve" \
  -H "Content-Type: application/json" \
  -d '{"user_id": 1, "event_id": 1}'
```

4. **Check Ticket Status:**
```bash
curl "http://localhost:8000/tickets/1"
```

### Via Database Direct Access

```bash
# Connect to database
docker compose exec db psql -U events -d events

# Check tables
\dt

# View tickets
SELECT * FROM tickets;

# View events  
SELECT * FROM events;
```

## Expected Results

### Successful Test Indicators

✅ **Pytest Tests:**
- All tests pass
- No import errors
- Database operations complete successfully

✅ **Manual Testing:**  
- User/event creation succeeds
- Ticket reservation works
- Ticket status changes from "reserved" to "expired"
- API returns expected JSON responses

✅ **Celery Integration:**
- Workers show as active in logs
- Tasks execute without errors
- Database reflects status changes
- Worker logs show task completion

### Common Issues and Solutions

❌ **Connection Errors:**
- Ensure all Docker containers are running
- Check container health: `docker compose ps`
- Verify network connectivity between containers

❌ **Import Errors:**
- Run tests inside Docker containers, not on host
- Ensure Python path includes `/code`
- Check that all dependencies are installed

❌ **Database Errors:**
- Run migrations: `docker compose exec api alembic upgrade head`
- Check database connectivity
- Verify database schema matches models

## Monitoring and Debugging

### View Container Logs
```bash
# All services
docker compose logs

# Specific service
docker compose logs api
docker compose logs worker  
docker compose logs beat
docker compose logs db
```

### Check Service Health
```bash
# Container status
docker compose ps

# Resource usage
docker stats

# Network connectivity
docker compose exec api ping db
docker compose exec api ping redis
```

### Database Inspection
```bash
# Access database
docker compose exec db psql -U events -d events

# Check ticket statuses
SELECT id, status, created_at, updated_at FROM tickets ORDER BY created_at DESC LIMIT 10;
```

## Automated Testing in CI/CD

Add to your CI pipeline:
```yaml
- name: Run Celery Tests
  run: |
    docker compose up -d
    docker compose exec -T api pytest tests/test_celery_expire.py
    docker compose down
```

This ensures the Celery system works in automated environments.
