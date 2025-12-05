from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from typing import List, Optional
from fastapi import HTTPException, status
from app.models.event import Event
from app.models.user import User
from app.schemas.event import EventCreate, EventUpdate


class EventService:
    @staticmethod
    async def create_event(
        db: AsyncSession,
        event_data: EventCreate,
        user_id: int
    ) -> Event:
        """Create a new event."""
        if event_data.total_seats <= 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Total seats must be greater than 0"
            )
        
        db_event = Event(
            **event_data.model_dump(),
            created_by=user_id,
            available_seats=event_data.total_seats
        )
        db.add(db_event)
        await db.commit()
        await db.refresh(db_event)
        return db_event
    
    @staticmethod
    async def get_event(db: AsyncSession, event_id: int) -> Optional[Event]:
        """Get event by ID."""
        result = await db.execute(
            select(Event).where(Event.id == event_id)
        )
        return result.scalar_one_or_none()
    
    @staticmethod
    async def get_events(
        db: AsyncSession,
        skip: int = 0,
        limit: int = 100,
        is_active: Optional[bool] = None
    ) -> List[Event]:
        """Get list of events with optional filtering."""
        query = select(Event)
        
        if is_active is not None:
            query = query.where(Event.is_active == is_active)
        
        query = query.order_by(Event.event_date).offset(skip).limit(limit)
        result = await db.execute(query)
        return list(result.scalars().all())
    
    @staticmethod
    async def update_event(
        db: AsyncSession,
        event_id: int,
        event_data: EventUpdate,
        user_id: int
    ) -> Event:
        """Update an event (only admin or creator can update)."""
        event = await EventService.get_event(db, event_id)
        if not event:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found"
            )
        
        # Check if user is admin or creator
        user_result = await db.execute(select(User).where(User.id == user_id))
        user = user_result.scalar_one()
        
        if user.role.value != "admin" and event.created_by != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to update this event"
            )
        
        update_data = event_data.model_dump(exclude_unset=True)
        
        # If total_seats is being updated, adjust available_seats
        if "total_seats" in update_data:
            new_total = update_data["total_seats"]
            current_booked = event.total_seats - event.available_seats
            if new_total < current_booked:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Cannot reduce total seats below {current_booked} (currently booked)"
                )
            update_data["available_seats"] = new_total - current_booked
        
        for field, value in update_data.items():
            setattr(event, field, value)
        
        await db.commit()
        await db.refresh(event)
        return event
    
    @staticmethod
    async def delete_event(
        db: AsyncSession,
        event_id: int,
        user_id: int
    ) -> bool:
        """Delete an event (only admin or creator can delete)."""
        event = await EventService.get_event(db, event_id)
        if not event:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found"
            )
        
        # Check if user is admin or creator
        user_result = await db.execute(select(User).where(User.id == user_id))
        user = user_result.scalar_one()
        
        if user.role.value != "admin" and event.created_by != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to delete this event"
            )
        
        await db.delete(event)
        await db.commit()
        return True
    
    @staticmethod
    async def get_available_seats(db: AsyncSession, event_id: int) -> int:
        """Get available seats for an event."""
        event = await EventService.get_event(db, event_id)
        if not event:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found"
            )
        return event.available_seats

