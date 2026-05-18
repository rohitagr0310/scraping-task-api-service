import pytest
from uuid import uuid4


@pytest.mark.asyncio
async def test_get_users_success(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}
    response = await client.get("/api/v1/admin/users/", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert "data" in data
    assert data["message"] == "Users retrieved successfully"


@pytest.mark.asyncio
async def test_get_users_unauthorized(client):
    response = await client.get("/api/v1/admin/users/")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_users_forbidden(client, user_token):
    headers = {"Authorization": f"Bearer {user_token}"}
    response = await client.get("/api/v1/admin/users/", headers=headers)
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_create_user_success(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}
    user_data = {
        "username": "newuser",
        "password": "newpass123",
        "role": "user",
    }
    response = await client.post(
        "/api/v1/admin/users/", json=user_data, headers=headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "User created successfully"
    assert "id" in data["data"]


@pytest.mark.asyncio
async def test_create_user_unauthorized(client):
    user_data = {
        "username": "newuser",
        "password": "newpass123",
        "role": "user",
    }
    response = await client.post("/api/v1/admin/users/", json=user_data)
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_create_user_validation_error(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}
    user_data = {
        "username": "",
        "password": "123",
        "role": "user",
    }
    response = await client.post(
        "/api/v1/admin/users/", json=user_data, headers=headers
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_get_user_by_id_success(client, admin_token, test_user):
    headers = {"Authorization": f"Bearer {admin_token}"}
    response = await client.get(f"/api/v1/admin/users/{test_user.id}", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "User retrieved successfully"
    assert data["data"]["username"] == test_user.username


@pytest.mark.asyncio
async def test_get_user_by_id_not_found(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}
    fake_id = str(uuid4())
    response = await client.get(f"/api/v1/admin/users/{fake_id}", headers=headers)
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_update_user_success(client, admin_token, test_user):
    headers = {"Authorization": f"Bearer {admin_token}"}
    update_data = {"username": "updateduser"}
    response = await client.put(
        f"/api/v1/admin/users/{test_user.id}", json=update_data, headers=headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "User updated successfully"
    assert data["data"]["username"] == "updateduser"


@pytest.mark.asyncio
async def test_update_user_not_found(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}
    fake_id = str(uuid4())
    update_data = {"name": "Updated Name"}
    response = await client.put(
        f"/api/v1/admin/users/{fake_id}", json=update_data, headers=headers
    )
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_change_user_password_success(client, admin_token, test_user):
    headers = {"Authorization": f"Bearer {admin_token}"}
    password_data = {"new_password": "newpassword123"}
    response = await client.put(
        f"/api/v1/admin/users/{test_user.id}/change-password",
        json=password_data,
        headers=headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Password changed successfully"
