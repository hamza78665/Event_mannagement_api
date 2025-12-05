import pytest
from httpx import AsyncClient
from datetime import datetime, timedelta


@pytest.mark.asyncio
async def test_create_event(client: AsyncClient, test_admin):
    """Test creating an event (admin only)."""
    # Login as admin
    login_response = await client.post(
        "/auth/login",
        json={"email": "admin@example.com", "password": "adminpass123"}
    )
    token = login_response.json()["access_token"]
    
    event_date = datetime.utcnow() + timedelta(days=30)
    response = await client.post(
        "/events",
        json={
            "title": "Test Concert",
            "description": "A test concert",
            "location": "Test Venue",
            "event_date": event_date.isoformat(),
            "total_seats": 100,
            "price_per_seat": 5000  # $50.00
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Concert"
    assert data["available_seats"] == 100


@pytest.mark.asyncio
async def test_create_event_non_admin(client: AsyncClient, auth_token):
    """Test creating event as non-admin (should fail)."""
    event_date = datetime.utcnow() + timedelta(days=30)
    response = await client.post(
        "/events",
        json={
            "title": "Test Concert",
            "description": "A test concert",
            "location": "Test Venue",
            "event_date": event_date.isoformat(),
            "total_seats": 100,
            "price_per_seat": 5000
        },
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_get_events(client: AsyncClient):
    """Test getting list of events."""
    response = await client.get("/events")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


@pytest.mark.asyncio
async def test_get_event(client: AsyncClient, test_admin):
    """Test getting a specific event."""
    # Create event first
    login_response = await client.post(
        "/auth/login",
        json={"email": "admin@example.com", "password": "adminpass123"}
    )
    token = login_response.json()["access_token"]
    
    event_date = datetime.utcnow() + timedelta(days=30)
    create_response = await client.post(
        "/events",
        json={
            "title": "Test Event",
            "location": "Test Location",
            "event_date": event_date.isoformat(),
            "total_seats": 50,
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    event_id = create_response.json()["id"]
    
    # Get event
    response = await client.get(f"/events/{event_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == event_id

