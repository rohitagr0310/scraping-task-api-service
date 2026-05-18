import pytest
from uuid import uuid4
from app.models.change_preference_log import ChangePreferenceLog
import pytest_asyncio


@pytest_asyncio.fixture
async def test_change_log(test_engine, test_user, test_product):
    # Create change preference log in a separate session and commit it to the database
    from sqlalchemy.ext.asyncio import async_sessionmaker

    session_factory = async_sessionmaker(
        bind=test_engine,
        autoflush=False,
        expire_on_commit=False,
    )
    async with session_factory() as session:
        log = ChangePreferenceLog(
            product_id=test_product.id,
            old_preferred_tool="BEAUTIFULSOUP",
            new_preferred_tool="PLAYWRIGHT",
            changed_by=test_user.id,
        )
        session.add(log)
        await session.commit()
        await session.refresh(log)
        return log


@pytest.mark.asyncio
async def test_get_change_preference_logs_success(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}
    response = await client.get(
        "/api/v1/admin/change-preference-logs/", headers=headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Change preference logs retrieved successfully"


@pytest.mark.asyncio
async def test_get_change_preference_log_by_id_success(
    client, admin_token, test_change_log
):
    headers = {"Authorization": f"Bearer {admin_token}"}
    response = await client.get(
        f"/api/v1/admin/change-preference-logs/{test_change_log.id}", headers=headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Change preference log retrieved successfully"


@pytest.mark.asyncio
async def test_get_change_preference_logs_for_product_success(
    client, admin_token, test_product
):
    headers = {"Authorization": f"Bearer {admin_token}"}
    response = await client.get(
        f"/api/v1/admin/change-preference-logs/product/{test_product.id}",
        headers=headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert (
        data["message"] == "Change preference logs for product retrieved successfully"
    )


@pytest.mark.asyncio
async def test_get_change_preference_logs_for_product_not_found(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}
    fake_id = str(uuid4())
    response = await client.get(
        f"/api/v1/admin/change-preference-logs/product/{fake_id}", headers=headers
    )
    assert response.status_code == 404
