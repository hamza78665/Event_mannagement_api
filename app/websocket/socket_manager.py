"""
Socket.io Manager for Real-time Notifications

Socket.io Handshaking Process:
1. Client initiates connection with a handshake request (transport polling/websocket)
2. Server responds with session ID and connection details
3. Client confirms connection and can start sending/receiving events
4. Events are then emitted/received bidirectionally

This implementation uses python-socketio with AsyncServer for FastAPI compatibility.
"""
import socketio
from typing import Dict, Optional
from app.config import settings

# Create AsyncServer for Socket.io
# cors_allowed_origins allows cross-origin connections
# async_mode='asgi' enables ASGI compatibility with FastAPI
# cors_credentials=True allows credentials in CORS
# allow_upgrades=True enables WebSocket upgrade
sio = socketio.AsyncServer(
    async_mode='asgi',
    cors_allowed_origins="*",  # In production, specify allowed origins
    cors_credentials=True,
    allow_upgrades=True,
    logger=True,
    engineio_logger=True,
    ping_timeout=60,
    ping_interval=25
)

# Store connected users: {user_id: sid}
connected_users: Dict[int, str] = {}


@sio.on('connect')
async def connect(sid, environ, auth):
    """
    Handle Socket.io connection handshake.
    
    Args:
        sid: Session ID assigned by Socket.io
        environ: WSGI environment dictionary
        auth: Authentication data from client (optional)
    
    Returns:
        False to reject connection, or nothing to accept
    """
    try:
        print(f"Client attempting to connect: {sid}, auth: {auth}, environ keys: {list(environ.keys())[:5] if environ else None}")
        
        # Extract user_id from auth if provided
        # In production, verify JWT token here
        user_id = None
        if auth:
            if isinstance(auth, dict):
                user_id = auth.get("user_id")
            elif isinstance(auth, str):
                # Handle case where auth might be a JSON string
                import json
                try:
                    auth_dict = json.loads(auth)
                    user_id = auth_dict.get("user_id")
                except Exception as e:
                    print(f"Error parsing auth string: {e}")
        
        # Store connection (allow anonymous connections too)
        if user_id:
            try:
                user_id = int(user_id)
                connected_users[user_id] = sid
                print(f"✅ User {user_id} connected with session {sid}")
            except (ValueError, TypeError) as e:
                print(f"Invalid user_id format: {e}, allowing anonymous connection")
        else:
            print(f"✅ Anonymous user connected with session {sid}")
        
        # Emit connection confirmation
        await sio.emit('connected', {'message': 'Connection established', 'sid': sid}, room=sid)
        return True
    except Exception as e:
        print(f"❌ Error in connect handler: {e}")
        import traceback
        traceback.print_exc()
        # Don't reject connection on error, allow it to proceed
        return True


@sio.on('disconnect')
async def disconnect(sid):
    """Handle Socket.io disconnection."""
    print(f"Client disconnected: {sid}")
    
    # Remove from connected users
    user_id_to_remove = None
    for uid, session_id in connected_users.items():
        if session_id == sid:
            user_id_to_remove = uid
            break
    
    if user_id_to_remove:
        del connected_users[user_id_to_remove]
        print(f"User {user_id_to_remove} disconnected")


@sio.on('join_room')
async def join_room(sid, data):
    """
    Allow clients to join specific rooms (e.g., event rooms for real-time updates).
    
    Args:
        sid: Session ID
        data: Dictionary with 'room' key (e.g., {'room': 'event_123'})
    """
    if 'room' in data:
        room = data['room']
        await sio.enter_room(sid, room)
        await sio.emit('joined_room', {'room': room}, room=sid)
        print(f"Session {sid} joined room {room}")


@sio.on('leave_room')
async def leave_room(sid, data):
    """Allow clients to leave specific rooms."""
    if 'room' in data:
        room = data['room']
        await sio.leave_room(sid, room)
        await sio.emit('left_room', {'room': room}, room=sid)
        print(f"Session {sid} left room {room}")


@sio.on('authenticate')
async def authenticate(sid, data):
    """Handle authentication after connection (if auth not sent during handshake)."""
    try:
        if isinstance(data, dict) and 'user_id' in data:
            user_id = int(data['user_id'])
            connected_users[user_id] = sid
            await sio.emit('authenticated', {'user_id': user_id}, room=sid)
            print(f"✅ User {user_id} authenticated with session {sid}")
    except Exception as e:
        print(f"Error in authenticate: {e}")


# Socket.io wrapper for ASGI
socket_manager = socketio.ASGIApp(sio)


async def send_notification_to_user(user_id: int, event: str, data: dict):
    """
    Send notification to a specific user if they are connected.
    
    Args:
        user_id: User ID to send notification to
        event: Socket.io event name
        data: Data to send
    """
    if user_id in connected_users:
        sid = connected_users[user_id]
        await sio.emit(event, data, room=sid)
        print(f"Notification sent to user {user_id}: {event}")
        return True
    print(f"User {user_id} not connected, notification queued (not implemented)")
    return False


async def broadcast_to_room(room: str, event: str, data: dict):
    """
    Broadcast notification to all clients in a room.
    
    Args:
        room: Room name (e.g., 'event_123')
        event: Socket.io event name
        data: Data to send
    """
    await sio.emit(event, data, room=room)
    print(f"Broadcast to room {room}: {event}")


async def init_socketio(app):
    """Initialize Socket.io with FastAPI app."""
    # Socket.io is already initialized as ASGI app
    # Mount it to FastAPI app
    pass

