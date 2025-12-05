from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.database import get_db
from app.schemas.booking import BookingCreate, BookingResponse, BookingStatusUpdate
from sqlalchemy import select
from app.models.user import User
from app.models.event import Event
from app.models.booking import BookingStatus
from app.services.booking_service import BookingService
from app.services.notification_service import NotificationService
from app.utils.dependencies import get_current_active_user, get_current_admin_user
from app.websocket.socket_manager import send_notification_to_user, broadcast_to_room

router = APIRouter(prefix="/bookings", tags=["Bookings"])


@router.post("", response_model=BookingResponse, status_code=status.HTTP_201_CREATED)
async def create_booking(
    booking_data: BookingCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
    background_tasks: BackgroundTasks = None
):
    """Create a new booking."""
    # Create booking
    booking = await BookingService.create_booking(db, booking_data, current_user.id)
    
    # Send confirmation notification in background
    if background_tasks:
        background_tasks.add_task(
            NotificationService.process_booking_notifications,
            db,
            booking.id
        )
        
        # Send real-time notification via Socket.io
        background_tasks.add_task(
            send_notification_to_user,
            current_user.id,
            "booking_confirmed",
            {
                "booking_id": booking.id,
                "booking_reference": booking.booking_reference,
                "event_id": booking.event_id,
                "num_seats": booking.num_seats
            }
        )
        
        # Get event to access available_seats
        event_result = await db.execute(
            select(Event).where(Event.id == booking.event_id)
        )
        event = event_result.scalar_one()
        
        # Broadcast seat availability update
        background_tasks.add_task(
            broadcast_to_room,
            f"event_{booking.event_id}",
            "seat_availability_updated",
            {
                "event_id": booking.event_id,
                "available_seats": event.available_seats
            }
        )
    
    return booking


@router.get("", response_model=List[BookingResponse])
async def get_my_bookings(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all bookings for the current user."""
    bookings = await BookingService.get_user_bookings(db, current_user.id)
    return bookings


@router.get("/{booking_id}", response_model=BookingResponse)
async def get_booking(
    booking_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get booking by ID."""
    booking = await BookingService.get_booking(db, booking_id, current_user.id)
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )
    return booking


@router.post("/{booking_id}/cancel", response_model=BookingResponse)
async def cancel_booking(
    booking_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
    background_tasks: BackgroundTasks = None
):
    """Cancel a booking."""
    booking = await BookingService.cancel_booking(db, booking_id, current_user.id)
    
    # Broadcast seat availability update
    if background_tasks:
        event_result = await db.execute(
            select(Event).where(Event.id == booking.event_id)
        )
        event = event_result.scalar_one()
        
        background_tasks.add_task(
            broadcast_to_room,
            f"event_{booking.event_id}",
            "seat_availability_updated",
            {
                "event_id": booking.event_id,
                "available_seats": event.available_seats
            }
        )
    
    return booking


@router.get("/event/{event_id}", response_model=List[BookingResponse])
async def get_event_bookings(
    event_id: int,
    current_user: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all bookings for an event (Admin only)."""
    bookings = await BookingService.get_event_bookings(db, event_id)
    return bookings

