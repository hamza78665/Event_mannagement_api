from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class EventCreate(BaseModel):
    title: str
    description: Optional[str] = None
    location: str
    event_date: datetime
    total_seats: int
    price_per_seat: int = 0  # in cents


class EventUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    location: Optional[str] = None
    event_date: Optional[datetime] = None
    total_seats: Optional[int] = None
    price_per_seat: Optional[int] = None
    is_active: Optional[bool] = None


class EventResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    location: str
    event_date: datetime
    total_seats: int
    available_seats: int
    price_per_seat: int
    is_active: bool
    created_by: int
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True

