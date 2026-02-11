import pytest
from app.models.user import User
from app.core.auth import get_password_hash


@pytest.mark.asyncio
async def test_login_success(client, test_user):
    response = await client.post(
        "/api/v1/auth/login", json={"username": "testuser", "password": "password123"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data["data"]
    assert data["message"] == "Login successful"


@pytest.mark.asyncio
async def test_login_invalid_credentials(client, test_user):
    response = await client.post(
        "/api/v1/auth/login", json={"username": "testuser", "password": "wrongpassword"}
    )
    assert response.status_code == 401
    data = response.json()
    assert "Incorrect username or password" in data["detail"]


@pytest.mark.asyncio
async def test_login_nonexistent_user(client):
    response = await client.post(
        "/api/v1/auth/login",
        json={"username": "nonexistent", "password": "password123"},
    )
    assert response.status_code == 401
    data = response.json()
    assert "Incorrect username or password" in data["detail"]


@pytest.mark.asyncio
async def test_login_validation_error(client):
    response = await client.post(
        "/api/v1/auth/login", json={"username": "", "password": ""}
    )
    # Empty strings should fail validation and return 401
    # since the API authenticates before validating
    assert response.status_code == 401
