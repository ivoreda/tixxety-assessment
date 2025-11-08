from pydantic import BaseModel
import os


class Settings(BaseModel):
    app_env: str = os.getenv("APP_ENV", "local")
    api_port: int = int(os.getenv("API_PORT", 8000))
    database_async_url: str = os.getenv("DATABASE_ASYNC_URL")
    database_sync_url: str = os.getenv("DATABASE_SYNC_URL")
    redis_url: str = os.getenv("REDIS_URL")
    ticket_reserve_ttl: int = int(os.getenv("TICKET_RESERVE_TTL", 120))


settings = Settings()