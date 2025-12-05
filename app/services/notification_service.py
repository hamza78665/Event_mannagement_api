import asyncio
from typing import Optional
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, cast, String
from app.models.booking import Booking, BookingStatus
from app.models.event import Event
from app.models.user import User
from app.config import settings
import aiohttp
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


class NotificationService:
    @staticmethod
    async def send_booking_confirmation(
        booking: Booking,
        event: Event,
        user: User
    ) -> bool:
        """Send booking confirmation notification."""
        try:
            # Send email notification
            if settings.SMTP_HOST and settings.SMTP_USER:
                await NotificationService._send_email(
                    to_email=user.email,
                    subject=f"Booking Confirmation - {event.title}",
                    body=NotificationService._generate_booking_confirmation_email(
                        booking, event, user
                    )
                )
            
            # Send SMS notification (if configured)
            if settings.SMS_API_KEY and settings.SMS_API_URL:
                await NotificationService._send_sms(
                    phone_number=user.email,  # In real app, use phone_number field
                    message=f"Your booking {booking.booking_reference} for {event.title} is confirmed!"
                )
            
            return True
        except Exception as e:
            print(f"Error sending booking confirmation: {e}")
            return False
    
    @staticmethod
    async def send_event_reminder(
        booking: Booking,
        event: Event,
        user: User
    ) -> bool:
        """Send event reminder notification."""
        try:
            # Send email reminder
            if settings.SMTP_HOST and settings.SMTP_USER:
                await NotificationService._send_email(
                    to_email=user.email,
                    subject=f"Reminder: {event.title} - {event.event_date.strftime('%Y-%m-%d %H:%M')}",
                    body=NotificationService._generate_event_reminder_email(
                        booking, event, user
                    )
                )
            
            return True
        except Exception as e:
            print(f"Error sending event reminder: {e}")
            return False
    
    @staticmethod
    async def _send_email(to_email: str, subject: str, body: str) -> bool:
        """Send email using SMTP."""
        if not all([settings.SMTP_HOST, settings.SMTP_USER, settings.SMTP_PASSWORD]):
            print("SMTP not configured, skipping email")
            return False
        
        try:
            msg = MIMEMultipart()
            msg['From'] = settings.SMTP_FROM_EMAIL or settings.SMTP_USER
            msg['To'] = to_email
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'html'))
            
            # Use asyncio to run in thread pool
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                None,
                lambda: NotificationService._send_smtp(msg, to_email)
            )
            return True
        except Exception as e:
            print(f"Error sending email: {e}")
            return False
    
    @staticmethod
    def _send_smtp(msg: MIMEMultipart, to_email: str):
        """Synchronous SMTP send."""
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.send_message(msg)
    
    @staticmethod
    async def _send_sms(phone_number: str, message: str) -> bool:
        """Send SMS notification."""
        if not settings.SMS_API_KEY or not settings.SMS_API_URL:
            print("SMS not configured, skipping SMS")
            return False
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    settings.SMS_API_URL,
                    json={
                        "phone": phone_number,
                        "message": message
                    },
                    headers={"Authorization": f"Bearer {settings.SMS_API_KEY}"}
                ) as response:
                    return response.status == 200
        except Exception as e:
            print(f"Error sending SMS: {e}")
            return False
    
    @staticmethod
    def _generate_booking_confirmation_email(
        booking: Booking,
        event: Event,
        user: User
    ) -> str:
        """Generate HTML email for booking confirmation."""
        return f"""
        <html>
        <body>
            <h2>Booking Confirmation</h2>
            <p>Dear {user.full_name or user.username},</p>
            <p>Your booking has been confirmed!</p>
            <ul>
                <li><strong>Booking Reference:</strong> {booking.booking_reference}</li>
                <li><strong>Event:</strong> {event.title}</li>
                <li><strong>Location:</strong> {event.location}</li>
                <li><strong>Date:</strong> {event.event_date.strftime('%Y-%m-%d %H:%M')}</li>
                <li><strong>Number of Seats:</strong> {booking.num_seats}</li>
                <li><strong>Total Price:</strong> ${booking.total_price / 100:.2f}</li>
            </ul>
            <p>Thank you for your booking!</p>
        </body>
        </html>
        """
    
    @staticmethod
    def _generate_event_reminder_email(
        booking: Booking,
        event: Event,
        user: User
    ) -> str:
        """Generate HTML email for event reminder."""
        return f"""
        <html>
        <body>
            <h2>Event Reminder</h2>
            <p>Dear {user.full_name or user.username},</p>
            <p>This is a reminder that your event is coming up soon!</p>
            <ul>
                <li><strong>Event:</strong> {event.title}</li>
                <li><strong>Location:</strong> {event.location}</li>
                <li><strong>Date:</strong> {event.event_date.strftime('%Y-%m-%d %H:%M')}</li>
                <li><strong>Booking Reference:</strong> {booking.booking_reference}</li>
                <li><strong>Number of Seats:</strong> {booking.num_seats}</li>
            </ul>
            <p>We look forward to seeing you there!</p>
        </body>
        </html>
        """
    
    @staticmethod
    async def process_booking_notifications(
        db: AsyncSession,
        booking_id: int
    ):
        """Process booking notifications as background task."""
        result = await db.execute(
            select(Booking).where(Booking.id == booking_id)
        )
        booking = result.scalar_one_or_none()
        
        if not booking:
            return
        
        # Get related data
        event_result = await db.execute(select(Event).where(Event.id == booking.event_id))
        event = event_result.scalar_one()
        
        user_result = await db.execute(select(User).where(User.id == booking.user_id))
        user = user_result.scalar_one()
        
        # Send confirmation if not sent
        if not booking.notification_sent:
            await NotificationService.send_booking_confirmation(booking, event, user)
            booking.notification_sent = True
            await db.commit()
            await db.refresh(booking)
    
    @staticmethod
    async def process_event_reminders(db: AsyncSession):
        """Process event reminders for upcoming events."""
        # Get events happening in next 24 hours
        tomorrow = datetime.utcnow() + timedelta(hours=24)
        now = datetime.utcnow()
        
        result = await db.execute(
            select(Event)
            .where(Event.event_date.between(now, tomorrow))
            .where(Event.is_active == True)
        )
        events = result.scalars().all()
        
        for event in events:
            # Get all confirmed bookings for this event
            bookings_result = await db.execute(
                select(Booking)
                .where(Booking.event_id == event.id)
                .where(
                    cast(Booking.status, String).in_(
                        [BookingStatus.CONFIRMED.value, BookingStatus.CONFIRMED.name]
                    )
                )
                .where(Booking.reminder_sent == False)
            )
            bookings = bookings_result.scalars().all()
            
            for booking in bookings:
                user_result = await db.execute(select(User).where(User.id == booking.user_id))
                user = user_result.scalar_one()
                
                await NotificationService.send_event_reminder(booking, event, user)
                booking.reminder_sent = True
                await db.commit()

