import pytest
from httpx import AsyncClient
from datetime import datetime, timedelta


@pytest.mark.asyncio
async def test_create_booking(client: AsyncClient, test_user, test_admin):
    """Test creating a booking."""
    # Login as admin and create event
    admin_login = await client.post(
        "/auth/login",
        json={"email": "admin@example.com", "password": "adminpass123"}
    )
    admin_token = admin_login.json()["access_token"]
    
    event_date = datetime.utcnow() + timedelta(days=30)
    event_response = await client.post(
        "/events",
        json={
            "title": "Test Event",
            "location": "Test Location",
            "event_date": event_date.isoformat(),
            "total_seats": 100,
            "price_per_seat": 5000
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    event_id = event_response.json()["id"]
    
    # Login as user and create booking
    user_login = await client.post(
        "/auth/login",
        json={"email": "test@example.com", "password": "testpass123"}
    )
    user_token = user_login.json()["access_token"]
    
    booking_response = await client.post(
        "/bookings",
        json={
            "event_id": event_id,
            "num_seats": 2
        },
        headers={"Authorization": f"Bearer {user_token}"}
    )
    assert booking_response.status_code == 201
    data = booking_response.json()
    assert data["num_seats"] == 2
    assert data["status"] == "confirmed"
    assert "booking_reference" in data


@pytest.mark.asyncio
async def test_get_my_bookings(client: AsyncClient, test_user, test_admin, auth_token):
    """Test getting user's bookings."""
    # Create event and booking first
    admin_login = await client.post(
        "/auth/login",
        json={"email": "admin@example.com", "password": "adminpass123"}
    )
    admin_token = admin_login.json()["access_token"]
    
    event_date = datetime.utcnow() + timedelta(days=30)
    event_response = await client.post(
        "/events",
        json={
            "title": "Test Event",
            "location": "Test Location",
            "event_date": event_date.isoformat(),
            "total_seats": 100,
            "price_per_seat": 5000
        },
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    event_id = event_response.json()["id"]
    
    # Create booking
    await client.post(
        "/bookings",
        json={"event_id": event_id, "num_seats": 1},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    # Get bookings
    response = await client.get(
        "/bookings",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0

