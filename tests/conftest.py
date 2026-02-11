import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import NullPool
from pathlib import Path
import sys
import pytest_asyncio

# Add the parent directory to sys.path to ensure app module is found
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.main import app
from app.database.database import get_db_session, Base
from app.models.user import User
from app.core.auth import get_password_hash, create_access_token
from app.models.products import Products
import os
from dotenv import load_dotenv

load_dotenv()

# Test database URL
TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URI")


@pytest_asyncio.fixture(scope="function")
async def test_engine():
    """Create a new engine for each test to avoid event loop conflicts"""
    engine = create_async_engine(
        TEST_DATABASE_URL,
        echo=False,
        poolclass=NullPool,
    )
    yield engine
    await engine.dispose()


@pytest_asyncio.fixture(scope="function", autouse=True)
async def setup_database(test_engine):
    # Create tables before each test
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    # Drop tables after each test
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def db_session(test_engine):
    session_factory = async_sessionmaker(
        bind=test_engine,
        autoflush=False,
        expire_on_commit=False,
    )
    async with session_factory() as session:
        yield session
        await session.rollback()


@pytest_asyncio.fixture
async def client(test_engine):
    session_factory = async_sessionmaker(
        bind=test_engine,
        autoflush=False,
        expire_on_commit=False,
    )

    async def override_get_db():
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_db_session] = override_get_db
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://testserver"
    ) as ac:
        yield ac
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def test_user(test_engine) -> User:
    # Create user in a separate session and commit it to the database
    session_factory = async_sessionmaker(
        bind=test_engine,
        autoflush=False,
        expire_on_commit=False,
    )
    async with session_factory() as session:
        user = User(
            username="testuser",
            password_hash=get_password_hash("password123"),
            role="user",
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)
        return user


@pytest_asyncio.fixture
async def test_admin(test_engine) -> User:
    # Create admin in a separate session and commit it to the database
    session_factory = async_sessionmaker(
        bind=test_engine,
        autoflush=False,
        expire_on_commit=False,
    )
    async with session_factory() as session:
        admin = User(
            username="testadmin",
            password_hash=get_password_hash("admin123"),
            role="admin",
        )
        session.add(admin)
        await session.commit()
        await session.refresh(admin)
        return admin


@pytest_asyncio.fixture
async def admin_token(test_admin) -> str:
    return create_access_token({"sub": test_admin.username, "role": test_admin.role})


@pytest_asyncio.fixture
async def user_token(test_user) -> str:
    return create_access_token({"sub": test_user.username, "role": test_user.role})


@pytest_asyncio.fixture
async def test_product(test_engine):
    # Create product with a preferred description in a separate session and commit it to the database
    from app.models.product_descriptions import ProductDescriptions

    session_factory = async_sessionmaker(
        bind=test_engine,
        autoflush=False,
        expire_on_commit=False,
    )
    async with session_factory() as session:
        product = Products(url="http://example.com")
        session.add(product)
        await session.flush()

        # Add a product description with BEAUTIFULSOUP tool
        description = ProductDescriptions(
            product_id=product.id,
            tool_used="BEAUTIFULSOUP",
            name="Test Product",
            description="Test description",
            price=99.99,
            is_preferred=True,
        )
        session.add(description)
        await session.commit()
        await session.refresh(product)
        return product
