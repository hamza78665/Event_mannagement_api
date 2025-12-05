# Email & Socket.IO Implementation Guide

## 📧 Email Implementation Details

### Where Email Logic is Located

**File: `app/services/notification_service.py`**

1. **Main Email Functions:**
   - `send_booking_confirmation()` - Lines 18-45
   - `send_event_reminder()` - Lines 48-68
   - `_send_email()` - Lines 71-93 (async wrapper)
   - `_send_smtp()` - Lines 96-100 (synchronous SMTP send)

2. **Email Templates:**
   - `_generate_booking_confirmation_email()` - Lines 120-150
   - `_generate_event_reminder_email()` - Lines 153-175

3. **Background Processing:**
   - `process_booking_notifications()` - Lines 178-202
   - Called automatically when booking is created (see `app/routers/bookings.py` line 32)

### How Email is Triggered

**File: `app/routers/bookings.py`**

When a booking is created (POST `/bookings`):
```python
# Line 31-35: Background task sends email
background_tasks.add_task(
    NotificationService.process_booking_notifications,
    db,
    booking.id
)
```

### Email Configuration

**File: `app/config.py`** - Lines 18-23

Email settings are loaded from `.env`:
- `SMTP_HOST` - SMTP server address
- `SMTP_PORT` - SMTP port (usually 587)
- `SMTP_USER` - Your email username
- `SMTP_PASSWORD` - Your email password/app password
- `SMTP_FROM_EMAIL` - Sender email address

## 🔌 Socket.IO Implementation Details

### Where Socket.IO Logic is Located

**File: `app/websocket/socket_manager.py`**

1. **Server Setup:**
   - `sio = socketio.AsyncServer()` - Lines 21-30
   - `socket_manager = socketio.ASGIApp(sio)` - Line 110

2. **Event Handlers:**
   - `connect()` - Lines 30-63 (handshake)
   - `disconnect()` - Lines 67-80
   - `join_room()` - Lines 84-96
   - `leave_room()` - Lines 100-106

3. **Notification Functions:**
   - `send_notification_to_user()` - Lines 113-128
   - `broadcast_to_room()` - Lines 131-141

### Where Socket.IO is Used

**File: `app/routers/bookings.py`**

1. **After Booking Creation** (Lines 38-48):
   ```python
   # Send real-time notification to user
   background_tasks.add_task(
       send_notification_to_user,
       current_user.id,
       "booking_confirmed",
       {...}
   )
   
   # Broadcast seat availability update
   background_tasks.add_task(
       broadcast_to_room,
       f"event_{booking.event_id}",
       "seat_availability_updated",
       {...}
   )
   ```

2. **After Booking Cancellation** (Lines 107-115):
   ```python
   # Broadcast seat availability update
   background_tasks.add_task(
       broadcast_to_room,
       f"event_{booking.event_id}",
       "seat_availability_updated",
       {...}
   )
   ```

**File: `app/routers/events.py`**

1. **After Event Creation** (Lines 30-37):
   ```python
   background_tasks.add_task(
       broadcast_to_room,
       "events",
       "new_event",
       {...}
   )
   ```

2. **After Event Update** (Lines 70-78):
   ```python
   background_tasks.add_task(
       broadcast_to_room,
       f"event_{event_id}",
       "event_updated",
       {...}
   )
   ```

**File: `app/main.py`**

- Line 66: Socket.IO mounted at `/socket.io`

## 🛠️ Complete Setup Instructions

### Step 1: Create `.env` File

Create `.env` in the root directory:

```env
# Database
DATABASE_URL=postgresql+asyncpg://postgres:hamza143@localhost:5432/event_management
SYNC_DATABASE_URL=postgresql://postgres:hamza143@localhost:5432/event_management

# JWT
SECRET_KEY=your-super-secret-key-change-this-in-production-min-32-chars
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Email - Gmail Example
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-16-char-app-password
SMTP_FROM_EMAIL=your-email@gmail.com

# Redis (optional)
REDIS_URL=redis://localhost:6379/0

# App
APP_NAME=Event Management API
DEBUG=True
```

### Step 2: Gmail Setup (Recommended for Testing)

1. **Enable 2-Factor Authentication** on your Google account
2. **Generate App Password:**
   - Visit: https://myaccount.google.com/apppasswords
   - Select "Mail" → "Other (Custom name)"
   - Name it "Event Management API"
   - Copy the 16-character password (format: `xxxx xxxx xxxx xxxx`)
3. **Update `.env`** with your email and the app password

### Step 3: Test Email Sending

1. **Start the server:**
   ```bash
   python run.py
   ```

2. **Create a booking via API:**
   - Go to http://localhost:8000/docs
   - POST `/bookings` with event_id and num_seats
   - Check server logs for email sending status
   - Check your inbox for confirmation email

3. **Check Logs:**
   - Success: "Email sent successfully"
   - Error: Check SMTP credentials
   - Not configured: "SMTP not configured, skipping email"

### Step 4: Test Socket.IO

**Option A: Use Test HTML Page**

1. **Open in browser:**
   ```
   http://localhost:8000/static/socketio_test.html
   ```

2. **Connect:**
   - Enter your User ID (e.g., 1)
   - Click "Connect"
   - You should see "Connected" status

3. **Join a room:**
   - Enter room name (e.g., `event_1`)
   - Click "Join Room"

4. **Test real-time updates:**
   - Create a booking via API
   - You should see "booking_confirmed" event in the log
   - You should see "seat_availability_updated" event

**Option B: Use Browser Console**

1. **Open browser console** (F12)
2. **Run this code:**
   ```javascript
   const socket = io('http://localhost:8000/socket.io', {
       transports: ['websocket', 'polling'],
       auth: { user_id: 1 }
   });
   
   socket.on('connect', () => console.log('Connected:', socket.id));
   socket.on('connected', (data) => console.log('Server:', data));
   socket.on('booking_confirmed', (data) => console.log('Booking:', data));
   socket.on('seat_availability_updated', (data) => console.log('Seats:', data));
   
   socket.emit('join_room', { room: 'event_1' });
   ```

**Option C: Use Python Client**

```python
import socketio

sio = socketio.Client()

@sio.event
def connect():
    print('Connected!')

@sio.event
def booking_confirmed(data):
    print('Booking:', data)

sio.connect('http://localhost:8000/socket.io', auth={'user_id': 1})
sio.emit('join_room', {'room': 'event_1'})
```

## 🔍 Troubleshooting

### Email Not Sending

1. **Check `.env` file exists** and has correct values
2. **Verify SMTP credentials:**
   - Gmail: Use app password, not regular password
   - Check firewall allows port 587
3. **Check server logs** for error messages
4. **Test SMTP connection:**
   ```python
   import smtplib
   server = smtplib.SMTP('smtp.gmail.com', 587)
   server.starttls()
   server.login('your-email@gmail.com', 'your-app-password')
   print("SMTP connection successful!")
   ```

### Socket.IO "Unsupported Version" Error

**This error occurs when visiting `http://localhost:8000/socket.io` directly in browser.**

**Solution:** Socket.IO requires a proper client connection. Use one of these:

1. **Test HTML page:** `http://localhost:8000/static/socketio_test.html`
2. **Browser console** (see Option B above)
3. **Python/JavaScript client** (see examples above)

### Socket.IO Not Connecting

1. **Check server is running** on port 8000
2. **Check CORS settings** in `app/websocket/socket_manager.py`
3. **Verify client version** matches server (python-socketio 5.x)
4. **Check browser console** for connection errors

## ✅ Verification Checklist

- [ ] `.env` file created with email settings
- [ ] Gmail app password generated and added to `.env`
- [ ] Server starts without errors
- [ ] Can create booking via API
- [ ] Email sent successfully (check inbox/logs)
- [ ] Socket.IO test page loads: `http://localhost:8000/static/socketio_test.html`
- [ ] Socket.IO connects successfully
- [ ] Real-time updates received when booking created

## 📝 Quick Reference

**Email Logic:** `app/services/notification_service.py`
**Socket.IO Logic:** `app/websocket/socket_manager.py`
**Email Trigger:** `app/routers/bookings.py` (line 32)
**Socket.IO Usage:** `app/routers/bookings.py` (lines 38-48, 107-115)
**Configuration:** `app/config.py` + `.env` file

