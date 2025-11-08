from sqlalchemy import Column, Integer, ForeignKey, DateTime, String, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .base import Base


class Ticket(Base):
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('user.id', ondelete='CASCADE'), nullable=False)
    event_id = Column(Integer, ForeignKey('event.id', ondelete='CASCADE'), nullable=False)
    status = Column(String(20), nullable=False, default='reserved') # reserved, paid, expired
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)


    user = relationship('User')
    event = relationship('Event')


Index('ix_ticket_event_status', Ticket.event_id, Ticket.status)