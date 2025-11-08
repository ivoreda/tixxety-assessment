from pydantic import BaseModel, Field
from datetime import datetime


class EventCreate(BaseModel):
    title: str
    description: str | None = None
    start_time: datetime
    end_time: datetime
    total_tickets: int = Field(ge=1)
    venue_address: str
    lat: float = Field(ge=-90, le=90)
    lon: float = Field(ge=-180, le=180)


class EventOut(BaseModel):
    id: int
    title: str
    description: str | None
    start_time: datetime
    end_time: datetime
    total_tickets: int
    venue_address: str

    class Config:
        from_attributes = True