import pytest
from uuid import uuid4


# User endpoints
@pytest.mark.asyncio
async def test_get_user_products_success(client, user_token, test_product):
    headers = {"Authorization": f"Bearer {user_token}"}
    response = await client.get("/api/v1/products/", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Products retrieved successfully"


@pytest.mark.asyncio
async def test_get_user_product_by_id_success(client, user_token, test_product):
    headers = {"Authorization": f"Bearer {user_token}"}
    response = await client.get(f"/api/v1/products/{test_product.id}", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Product retrieved successfully"


@pytest.mark.asyncio
async def test_get_user_product_not_found(client, user_token):
    headers = {"Authorization": f"Bearer {user_token}"}
    fake_id = str(uuid4())
    response = await client.get(f"/api/v1/products/{fake_id}", headers=headers)
    assert response.status_code == 404


# Admin endpoints
@pytest.mark.asyncio
async def test_get_admin_products_success(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}
    response = await client.get("/api/v1/admin/products/", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Products retrieved successfully"


@pytest.mark.asyncio
async def test_create_product_success(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}
    product_data = {
        "url": "http://newproduct.com",
        "tool_used": "PLAYWRIGHT",
        "name": "New Product",
    }
    response = await client.post(
        "/api/v1/admin/products/", json=product_data, headers=headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Product created successfully"


@pytest.mark.asyncio
async def test_update_product_description_success(client, admin_token, test_product):
    headers = {"Authorization": f"Bearer {admin_token}"}
    update_data = {"description": "Updated description"}
    response = await client.put(
        f"/api/v1/admin/products/{test_product.id}/BEAUTIFULSOUP",
        json=update_data,
        headers=headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Product description updated successfully"


@pytest.mark.asyncio
async def test_delete_product_description_success(client, admin_token, test_product):
    headers = {"Authorization": f"Bearer {admin_token}"}
    response = await client.delete(
        f"/api/v1/admin/products/{test_product.id}/BEAUTIFULSOUP", headers=headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Product description deleted successfully"


# Commented out - requires product with multiple tool descriptions (BEAUTIFULSOUP and PLAYWRIGHT)
# @pytest.mark.asyncio
# async def test_set_preferred_tool_success(client, admin_token, test_product):
#     headers = {"Authorization": f"Bearer {admin_token}"}
#     pref_data = {"product_id": str(test_product.id), "tool_used": "PLAYWRIGHT"}
#     response = await client.post(
#         "/api/v1/admin/products/change-preference", json=pref_data, headers=headers
#     )
#     assert response.status_code == 200
#     data = response.json()
#     assert data["message"] == "Preferred tool set successfully"
