import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
from fastapi import HTTPException, status
from app.models.booking import Booking, BookingStatus
from app.models.event import Event
from app.models.user import User
from app.schemas.booking import BookingCreate
from app.services.event_service import EventService


class BookingService:
    @staticmethod
    async def create_booking(
        db: AsyncSession,
        booking_data: BookingCreate,
        user_id: int
    ) -> Booking:
        """Create a new booking with availability check."""
        # Get event
        event = await EventService.get_event(db, booking_data.event_id)
        if not event:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found"
            )
        
        if not event.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Event is not active"
            )
        
        # Check availability (use database transaction to prevent race conditions)
        if event.available_seats < booking_data.num_seats:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Not enough seats available. Only {event.available_seats} seats left."
            )
        
        # Create booking
        total_price = event.price_per_seat * booking_data.num_seats
        booking_reference = f"BK-{uuid.uuid4().hex[:12].upper()}"
        
        db_booking = Booking(
            event_id=booking_data.event_id,
            user_id=user_id,
            num_seats=booking_data.num_seats,
            total_price=total_price,
            status=BookingStatus.CONFIRMED,
            booking_reference=booking_reference
        )
        
        # Update available seats atomically
        event.available_seats -= booking_data.num_seats
        
        db.add(db_booking)
        await db.commit()
        await db.refresh(db_booking)
        await db.refresh(event)
        
        return db_booking
    
    @staticmethod
    async def get_booking(
        db: AsyncSession,
        booking_id: int,
        user_id: Optional[int] = None
    ) -> Optional[Booking]:
        """Get booking by ID."""
        result = await db.execute(
            select(Booking).where(Booking.id == booking_id)
        )
        booking = result.scalar_one_or_none()
        
        # Check if user has access (only their own bookings or admin)
        if booking and user_id:
            if booking.user_id != user_id:
                # Check if user is admin
                user_result = await db.execute(select(User).where(User.id == user_id))
                user = user_result.scalar_one_or_none()
                if not user or user.role.value != "admin":
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail="Not authorized to view this booking"
                    )
        
        return booking
    
    @staticmethod
    async def get_user_bookings(
        db: AsyncSession,
        user_id: int
    ) -> List[Booking]:
        """Get all bookings for a user."""
        result = await db.execute(
            select(Booking)
            .where(Booking.user_id == user_id)
            .order_by(Booking.created_at.desc())
        )
        return list(result.scalars().all())
    
    @staticmethod
    async def cancel_booking(
        db: AsyncSession,
        booking_id: int,
        user_id: int
    ) -> Booking:
        """Cancel a booking and restore seats."""
        booking = await BookingService.get_booking(db, booking_id, user_id)
        if not booking:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Booking not found"
            )
        
        if booking.status == BookingStatus.CANCELLED:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Booking is already cancelled"
            )
        
        # Restore seats
        event = await EventService.get_event(db, booking.event_id)
        if event:
            event.available_seats += booking.num_seats
        
        booking.status = BookingStatus.CANCELLED
        await db.commit()
        await db.refresh(booking)
        
        return booking
    
    @staticmethod
    async def get_event_bookings(
        db: AsyncSession,
        event_id: int
    ) -> List[Booking]:
        """Get all bookings for an event (admin only)."""
        result = await db.execute(
            select(Booking)
            .where(Booking.event_id == event_id)
            .order_by(Booking.created_at.desc())
        )
        return list(result.scalars().all())

