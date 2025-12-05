# Socket.io Handshaking Implementation

## Understanding Socket.io Handshaking

Socket.io uses a handshaking process to establish connections between clients and servers. This implementation follows the proper handshaking protocol.

## Handshaking Process

### 1. **Client Initiates Connection**
The client sends an initial handshake request to the server:
```javascript
const socket = io('http://localhost:8000/socket.io', {
  auth: {
    user_id: 123,
    token: 'jwt-token'
  }
});
```

### 2. **Server Responds with Session Details**
The server processes the connection request in the `connect` event handler:
- Validates authentication (if provided)
- Assigns a unique Session ID (SID)
- Stores user session mapping
- Emits connection confirmation

### 3. **Client Confirms Connection**
The client receives the `connected` event with session details and can start sending/receiving events.

### 4. **Bidirectional Communication**
Once connected, both client and server can emit/receive events.

## Implementation Details

### Connection Handler (`app/websocket/socket_manager.py`)

```python
@sio.event
async def connect(sid, environ, auth):
    """
    Handle Socket.io connection handshake.
    
    Args:
        sid: Session ID assigned by Socket.io
        environ: WSGI environment dictionary
        auth: Authentication data from client
    """
    # Extract user_id from auth
    user_id = auth.get("user_id") if auth else None
    
    # Store connection mapping
    if user_id:
        connected_users[user_id] = sid
    
    # Emit connection confirmation
    await sio.emit('connected', {'message': 'Connection established', 'sid': sid}, room=sid)
    return True  # Accept connection
```

### Key Features

1. **Session Management**: Tracks connected users with `connected_users: Dict[int, str]` mapping user_id to session_id
2. **Room Joining**: Clients can join event-specific rooms for targeted notifications
3. **Targeted Notifications**: Send notifications to specific users via their session_id
4. **Broadcast Capabilities**: Broadcast to all clients in a room

## Usage Examples

### Client-Side Connection

```javascript
import io from 'socket.io-client';

// Connect with authentication
const socket = io('http://localhost:8000/socket.io', {
  auth: {
    user_id: 123,
    token: 'your-jwt-token'  // Verify in production
  }
});

// Listen for connection confirmation
socket.on('connected', (data) => {
  console.log('Connected with session:', data.sid);
});

// Join an event room for real-time updates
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

### Server-Side Event Emission

```python
# Send notification to specific user
await send_notification_to_user(
    user_id=123,
    event="booking_confirmed",
    data={"booking_id": 456, "booking_reference": "BK-ABC123"}
)

# Broadcast to all clients in a room
await broadcast_to_room(
    room="event_123",
    event="seat_availability_updated",
    data={"event_id": 123, "available_seats": 50}
)
```

## Security Considerations

1. **JWT Verification**: In production, verify JWT tokens in the `connect` handler
2. **CORS Configuration**: Configure allowed origins properly
3. **Rate Limiting**: Implement rate limiting for connection attempts
4. **Session Validation**: Validate user permissions before allowing room joins

## Events

### Client → Server
- `join_room` - Join a room (e.g., `{'room': 'event_123'}`)
- `leave_room` - Leave a room

### Server → Client
- `connected` - Connection established
- `joined_room` - Confirmation of joining a room
- `left_room` - Confirmation of leaving a room
- `booking_confirmed` - Booking confirmation notification
- `seat_availability_updated` - Real-time seat availability updates
- `event_updated` - Event information updates

## Disconnection Handling

The `disconnect` event handler automatically cleans up:
- Removes user from `connected_users` mapping
- Logs disconnection for debugging

## Best Practices

1. **Always verify authentication** in production
2. **Use rooms** for organizing clients by event/feature
3. **Handle reconnections** gracefully
4. **Log connection/disconnection** for debugging
5. **Implement heartbeat/ping** to detect stale connections

