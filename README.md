# Events API


FastAPI + async SQLAlchemy + Celery + Redis + Postgres with PostGIS. Tickets reserve for 2 minutes, then expire automatically via Celery.


## Features
- Create and list events
- Reserve and pay for tickets
- Auto expiry of unpaid tickets after 2 minutes
- For-you endpoint that returns events near a lat, lon using geospatial index
- Repository and service layers
- Pydantic request and response models
- Alembic migrations, PostGIS enabled
- Dockerized stack


## Run
1. Copy env
```bash
cp .env.example .env