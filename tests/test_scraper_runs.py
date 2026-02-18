import pytest


@pytest.mark.asyncio
async def test_get_scraper_runs_success(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}
    response = await client.get("/api/v1/admin/scraper-runs/", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Scraper runs retrieved successfully"
