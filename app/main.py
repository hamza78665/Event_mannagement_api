from fastapi import FastAPI, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import asyncio
from app.config import settings
from app.database import init_db
from app.routers import auth, events, bookings
from app.websocket.socket_manager import socket_manager
from app.services.notification_service import NotificationService
from app.database import AsyncSessionLocal


# Background task to send event reminders periodically
async def periodic_reminders():
    """Run periodic reminders check."""
    while True:
        try:
            async with AsyncSessionLocal() as db:
                await NotificationService.process_event_reminders(db)
        except Exception as e:
            print(f"Error in periodic reminders: {e}")
        
        # Run every hour
        await asyncio.sleep(3600)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events."""
    # Startup
    print("Starting up...")
    await init_db()
    
    # Start background task for reminders
    asyncio.create_task(periodic_reminders())
    
    yield
    
    # Shutdown
    print("Shutting down...")


# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    description="Event Booking and Notification API with Real-time Updates",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(events.router)
app.include_router(bookings.router)

# Mount Socket.io
app.mount("/socket.io", socket_manager)

# Mount static files for Socket.IO test page
try:
    app.mount("/static", StaticFiles(directory="static"), name="static")
except Exception:
    pass  # Static directory might not exist


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Event Management API",
        "docs": "/docs",
        "socketio": "/socket.io"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}

