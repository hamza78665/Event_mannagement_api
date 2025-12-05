# Environment Setup Guide

## Complete .env File Configuration

Create a `.env` file in the root directory with the following configuration:

```env
# ============================================
# DATABASE CONFIGURATION
# ============================================
DATABASE_URL=postgresql+asyncpg://postgres:hamza143@localhost:5432/event_management
SYNC_DATABASE_URL=postgresql://postgres:hamza143@localhost:5432/event_management

# ============================================
# JWT AUTHENTICATION
# ============================================
SECRET_KEY=your-super-secret-key-change-this-in-production-min-32-chars
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# ============================================
# REDIS (Optional - for Socket.io scaling)
# ============================================
REDIS_URL=redis://localhost:6379/0

# ============================================
# EMAIL CONFIGURATION (SMTP)
# ============================================
# Option 1: Gmail (Recommended for testing)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-specific-password
SMTP_FROM_EMAIL=your-email@gmail.com

# Option 2: Outlook/Hotmail
# SMTP_HOST=smtp-mail.outlook.com
# SMTP_PORT=587
# SMTP_USER=your-email@outlook.com
# SMTP_PASSWORD=your-password
# SMTP_FROM_EMAIL=your-email@outlook.com

# Option 3: SendGrid (Production)
# SMTP_HOST=smtp.sendgrid.net
# SMTP_PORT=587
# SMTP_USER=apikey
# SMTP_PASSWORD=your-sendgrid-api-key
# SMTP_FROM_EMAIL=noreply@yourdomain.com

# Option 4: Mailtrap (Testing - captures emails without sending)
# SMTP_HOST=sandbox.smtp.mailtrap.io
# SMTP_PORT=2525
# SMTP_USER=your-mailtrap-username
# SMTP_PASSWORD=your-mailtrap-password
# SMTP_FROM_EMAIL=test@example.com

# ============================================
# SMS CONFIGURATION (Optional)
# ============================================
# Uncomment and configure if you want SMS notifications
# SMS_API_KEY=your-sms-api-key
# SMS_API_URL=https://api.sms-provider.com

# ============================================
# APPLICATION SETTINGS
# ============================================
APP_NAME=Event Management API
DEBUG=True
```

## Email Setup Instructions

### For Gmail (Recommended for Testing)

1. **Enable 2-Factor Authentication** on your Google account
2. **Generate App Password**:
   - Go to: https://myaccount.google.com/apppasswords
   - Select "Mail" and "Other (Custom name)"
   - Enter "Event Management API"
   - Copy the 16-character password
3. **Update .env**:
   ```env
   SMTP_HOST=smtp.gmail.com
   SMTP_PORT=587
   SMTP_USER=your-email@gmail.com
   SMTP_PASSWORD=xxxx xxxx xxxx xxxx  # The 16-char app password
   SMTP_FROM_EMAIL=your-email@gmail.com
   ```

### For Mailtrap (Testing - No Real Emails Sent)

1. **Sign up** at https://mailtrap.io (free tier available)
2. **Get credentials** from your inbox settings
3. **Update .env**:
   ```env
   SMTP_HOST=sandbox.smtp.mailtrap.io
   SMTP_PORT=2525
   SMTP_USER=your-mailtrap-username
   SMTP_PASSWORD=your-mailtrap-password
   SMTP_FROM_EMAIL=test@example.com
   ```

### For SendGrid (Production)

1. **Sign up** at https://sendgrid.com
2. **Create API Key** with "Mail Send" permissions
3. **Update .env**:
   ```env
   SMTP_HOST=smtp.sendgrid.net
   SMTP_PORT=587
   SMTP_USER=apikey
   SMTP_PASSWORD=SG.your-sendgrid-api-key
   SMTP_FROM_EMAIL=noreply@yourdomain.com
   ```

## Email Testing

After configuring `.env`, test email sending:

1. **Create a booking** via API (POST `/bookings`)
2. **Check server logs** for email sending status
3. **Check your inbox** (or Mailtrap inbox if using Mailtrap)

## Socket.IO Setup

The Socket.IO server is configured at `/socket.io`. To connect from a client:

### JavaScript/TypeScript Client Example

```javascript
import io from 'socket.io-client';

// Connect to Socket.IO server
const socket = io('http://localhost:8000/socket.io', {
  transports: ['websocket', 'polling'],
  auth: {
    user_id: 1,  // Your user ID
    token: 'your-jwt-token'  // Optional: JWT token for auth
  }
});

// Listen for connection
socket.on('connect', () => {
  console.log('Connected:', socket.id);
});

// Listen for connection confirmation
socket.on('connected', (data) => {
  console.log('Server confirmed:', data);
});

// Join an event room
socket.emit('join_room', { room: 'event_123' });

// Listen for seat availability updates
socket.on('seat_availability_updated', (data) => {
  console.log('Available seats:', data.available_seats);
});

// Listen for booking confirmations
socket.on('booking_confirmed', (data) => {
  console.log('Booking confirmed:', data);
});
```

### Python Client Example

```python
import socketio

sio = socketio.Client()

@sio.event
def connect():
    print('Connected to server')

@sio.event
def connected(data):
    print('Server confirmed:', data)

@sio.event
def seat_availability_updated(data):
    print('Available seats:', data['available_seats'])

# Connect
sio.connect('http://localhost:8000/socket.io', 
            auth={'user_id': 1})

# Join room
sio.emit('join_room', {'room': 'event_123'})
```

## Verification Checklist

- [ ] `.env` file created in root directory
- [ ] Database credentials configured
- [ ] JWT secret key set (min 32 characters)
- [ ] SMTP settings configured (for email)
- [ ] Server starts without errors
- [ ] Can create bookings via API
- [ ] Emails are sent (check logs/inbox)
- [ ] Socket.IO connects successfully

## Troubleshooting

### Email Not Sending
- Check SMTP credentials are correct
- Verify firewall allows SMTP port (587/465)
- Check server logs for error messages
- For Gmail: Ensure app password is used (not regular password)

### Socket.IO Connection Issues
- Ensure server is running on port 8000
- Check CORS settings if connecting from browser
- Verify client uses compatible Socket.IO version (4.x or 5.x)
- Check browser console for errors

### Database Connection Issues
- Verify PostgreSQL is running
- Check database credentials
- Ensure database exists: `createdb event_management`

