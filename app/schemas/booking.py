from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from app.models.booking import BookingStatus


class BookingCreate(BaseModel):
    event_id: int
    num_seats: int


class BookingResponse(BaseModel):
    id: int
    event_id: int
    user_id: int
    num_seats: int
    total_price: int
    status: BookingStatus
    booking_reference: str
    notification_sent: bool
    reminder_sent: bool
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class BookingStatusUpdate(BaseModel):
    status: BookingStatus

