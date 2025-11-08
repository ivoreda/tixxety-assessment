from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from ..core.config import settings


sync_engine = create_engine(settings.database_sync_url, pool_pre_ping=True, future=True)
SyncSessionLocal = sessionmaker(bind=sync_engine, autoflush=False, autocommit=False)


def get_sync_session():
    with SyncSessionLocal() as session:
        yield session