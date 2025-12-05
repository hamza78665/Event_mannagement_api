from fastapi import APIRouter, Depends, HTTPException, status, Query, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from app.database import get_db
from app.schemas.event import EventCreate, EventUpdate, EventResponse
from app.models.user import User
from app.services.event_service import EventService
from app.utils.dependencies import get_current_active_user, get_current_admin_user
from app.websocket.socket_manager import broadcast_to_room

router = APIRouter(prefix="/events", tags=["Events"])


@router.post("", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
async def create_event(
    event_data: EventCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
    background_tasks: BackgroundTasks = None
):
    """Create a new event (Admin only)."""
    if current_user.role.value != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can create events"
        )
    
    event = await EventService.create_event(db, event_data, current_user.id)
    
    # Broadcast new event via Socket.io
    if background_tasks:
        background_tasks.add_task(
            broadcast_to_room,
            "events",
            "new_event",
            {"event_id": event.id, "title": event.title}
        )
    
    return event


@router.get("", response_model=List[EventResponse])
async def get_events(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    is_active: Optional[bool] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """Get list of events."""
    events = await EventService.get_events(db, skip=skip, limit=limit, is_active=is_active)
    return events


@router.get("/{event_id}", response_model=EventResponse)
async def get_event(
    event_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get event by ID."""
    event = await EventService.get_event(db, event_id)
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )
    return event


@router.put("/{event_id}", response_model=EventResponse)
async def update_event(
    event_id: int,
    event_data: EventUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
    background_tasks: BackgroundTasks = None
):
    """Update an event (Admin or creator only)."""
    event = await EventService.update_event(db, event_id, event_data, current_user.id)
    
    # Broadcast update via Socket.io
    if background_tasks:
        background_tasks.add_task(
            broadcast_to_room,
            f"event_{event_id}",
            "event_updated",
            {"event_id": event.id, "available_seats": event.available_seats}
        )
    
    return event


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_event(
    event_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete an event (Admin or creator only)."""
    await EventService.delete_event(db, event_id, current_user.id)
    return None


@router.get("/{event_id}/availability")
async def get_event_availability(
    event_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get available seats for an event."""
    available_seats = await EventService.get_available_seats(db, event_id)
    return {"event_id": event_id, "available_seats": available_seats}

