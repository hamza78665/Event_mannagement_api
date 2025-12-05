<<<<<<< HEAD
# Event Booking and Notification API

A comprehensive FastAPI backend for event management with real-time notifications, booking system, and role-based access control.

## Features

- **User Authentication**: JWT-based signup and login
- **Event CRUD**: Create, update, delete, and fetch events
- **Booking System**: Book seats/tickets with availability tracking
- **Real-time Seat Availability**: Socket.io integration for live updates
- **Background Notifications**: Email and SMS notifications for bookings and reminders
- **Asynchronous DB Operations**: Async SQLAlchemy with PostgreSQL
- **Role-based Access**: Admin and User roles with appropriate permissions
- **Auto-generated API Docs**: Swagger/OpenAPI at `/docs`

## Tech Stack

- FastAPI
- PostgreSQL (asyncpg)
- SQLAlchemy (async)
- Socket.io (python-socketio)
- JWT Authentication
- Alembic (migrations)

## Project Structure

```
event_mannagement/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application
│   ├── config.py               # Configuration settings
│   ├── database.py             # Database setup
│   ├── models/                 # SQLAlchemy models
│   │   ├── user.py
│   │   ├── event.py
│   │   └── booking.py
│   ├── schemas/                # Pydantic schemas
│   │   ├── user.py
│   │   ├── event.py
│   │   └── booking.py
│   ├── routers/                # API routers
│   │   ├── auth.py
│   │   ├── events.py
│   │   └── bookings.py
│   ├── services/               # Business logic
│   │   ├── auth_service.py
│   │   ├── event_service.py
│   │   ├── booking_service.py
│   │   └── notification_service.py
│   ├── utils/                  # Utilities
│   │   ├── security.py
│   │   └── dependencies.py
│   └── websocket/              # Socket.io integration
│       └── socket_manager.py
├── alembic/                    # Database migrations
├── tests/                      # Tests
├── requirements.txt
└── README.md
```

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

Create a `.env` file in the root directory (copy from `.env.example`):

```env
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/event_management
SYNC_DATABASE_URL=postgresql://postgres:postgres@localhost:5432/event_management
SECRET_KEY=your-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REDIS_URL=redis://localhost:6379/0
```

### 3. Setup Database

Create PostgreSQL database:

```bash
createdb event_management
```

Or use SQLite for development (update DATABASE_URL in `.env`):
```env
DATABASE_URL=sqlite+aiosqlite:///./event_management.db
SYNC_DATABASE_URL=sqlite:///./event_management.db
```

Run migrations:

```bash
alembic upgrade head
```

Or use the auto-creation (on first run, tables will be created automatically).

### 4. Create Admin User (Optional)

```bash
python scripts/create_admin.py
```

### 5. Run the Application

```bash
python run.py
```

Or using uvicorn directly:

```bash
uvicorn app.main:app --reload
```

The API will be available at:
- API: http://localhost:8000
- Docs: http://localhost:8000/docs
- Socket.io: http://localhost:8000/socket.io

## API Endpoints

### Authentication

- `POST /auth/signup` - Register new user
- `POST /auth/login` - Login and get JWT token
- `GET /auth/me` - Get current user info

### Events

- `POST /events` - Create event (Admin only)
- `GET /events` - List events
- `GET /events/{id}` - Get event details
- `PUT /events/{id}` - Update event (Admin/Creator)
- `DELETE /events/{id}` - Delete event (Admin/Creator)
- `GET /events/{id}/availability` - Get available seats

### Bookings

- `POST /bookings` - Create booking
- `GET /bookings` - Get user's bookings
- `GET /bookings/{id}` - Get booking details
- `POST /bookings/{id}/cancel` - Cancel booking
- `GET /bookings/event/{event_id}` - Get event bookings (Admin)

## Socket.io Integration

### Connection

Connect to Socket.io server:

```javascript
import io from 'socket.io-client';

const socket = io('http://localhost:8000/socket.io', {
  auth: {
    user_id: 123,  // User ID (verify via JWT in production)
    token: 'your-jwt-token'
  }
});

socket.on('connected', (data) => {
  console.log('Connected:', data);
});
```

### Events

- `join_room` - Join a room (e.g., `{'room': 'event_123'}`)
- `leave_room` - Leave a room
- `booking_confirmed` - Receive booking confirmation
- `seat_availability_updated` - Receive seat availability updates
- `event_updated` - Receive event updates

### Example

```javascript
// Join event room for real-time updates
socket.emit('join_room', { room: 'event_123' });

// Listen for seat availability updates
socket.on('seat_availability_updated', (data) => {
  console.log('Available seats:', data.available_seats);
});

// Listen for booking confirmations
socket.on('booking_confirmed', (data) => {
  console.log('Booking confirmed:', data.booking_reference);
});
```

## Socket.io Handshaking

The Socket.io implementation follows proper handshaking:

1. **Client initiates connection** with handshake request
2. **Server responds** with session ID and connection details
3. **Client confirms** connection
4. **Events can be emitted/received** bidirectionally

The connection handler (`connect` event) validates authentication and stores user sessions for targeted notifications.

## Background Tasks

The application includes background tasks for:

- **Booking Confirmations**: Sent via email/SMS when booking is created
- **Event Reminders**: Sent 24 hours before event (runs hourly)

## Testing

Run tests:

```bash
pytest
```

## Development

### Create Migration

```bash
alembic revision --autogenerate -m "Description"
alembic upgrade head
```

## Security Notes

- Change `SECRET_KEY` in production
- Configure CORS origins properly
- Implement proper JWT verification in Socket.io auth
- Use environment variables for sensitive data
- Hash passwords before storing

## License

MIT

=======
# Event_mannagement_api
This is a event mannagement api using socket.io to book seat and sent notification in email when seat is booked 
>>>>>>> e306d6873391b241db38bbe684e3f37888e3d0f5
