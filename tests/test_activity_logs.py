import pytest
from uuid import uuid4
from app.models.activity_log import ActivityLog
import pytest_asyncio


@pytest_asyncio.fixture
async def test_activity_log(test_engine):
    # Create activity log in a separate session and commit it to the database
    from sqlalchemy.ext.asyncio import async_sessionmaker

    session_factory = async_sessionmaker(
        bind=test_engine,
        autoflush=False,
        expire_on_commit=False,
    )
    async with session_factory() as session:
        log = ActivityLog(
            tool_used="BEAUTIFULSOUP",
            activity_type="FIELD_MISSING",
            product={"id": str(uuid4())},
            product_url="http://example.com",
        )
        session.add(log)
        await session.commit()
        await session.refresh(log)
        return log


@pytest.mark.asyncio
async def test_get_activity_logs_success(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}
    response = await client.get("/api/v1/admin/activity-logs/", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Activity logs retrieved successfully"


@pytest.mark.asyncio
async def test_get_activity_log_by_id_success(client, admin_token, test_activity_log):
    headers = {"Authorization": f"Bearer {admin_token}"}
    response = await client.get(
        f"/api/v1/admin/activity-logs/{test_activity_log.id}", headers=headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Activity log retrieved successfully"


@pytest.mark.asyncio
async def test_get_activity_log_not_found(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}
    fake_id = str(uuid4())
    response = await client.get(
        f"/api/v1/admin/activity-logs/{fake_id}", headers=headers
    )
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_update_activity_log_success(client, admin_token, test_activity_log):
    headers = {"Authorization": f"Bearer {admin_token}"}
    update_data = {"notes": "Updated notes"}
    response = await client.put(
        f"/api/v1/admin/activity-logs/{test_activity_log.id}",
        json=update_data,
        headers=headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Activity log updated successfully"
