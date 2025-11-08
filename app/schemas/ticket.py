from pydantic import BaseModel


class TicketReserve(BaseModel):
    user_id: int
    event_id: int


class TicketOut(BaseModel):
    id: int
    user_id: int
    event_id: int
    status: str

    class Config:
        from_attributes = True