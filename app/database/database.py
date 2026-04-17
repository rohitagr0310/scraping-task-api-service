"""
This module defines the Database class for managing database connections and sessions.
The Base class is defined as a declarative base for SQLAlchemy models.
"""

from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    create_async_engine,
    async_sessionmaker,
    AsyncEngine,
)
from sqlalchemy.orm import DeclarativeBase
from app.core.config import Configs
from app.core.constants import Constants

configs = Configs()
engine: AsyncEngine = create_async_engine(
    url=configs.DATABASE_URI,
    pool_size=Constants.DATABASE_POOL_SIZE,
    max_overflow=Constants.DATABASE_MAX_OVERFLOW,
    pool_recycle=Constants.DATABASE_POOL_RECYCLE,
    pool_timeout=Constants.DATABASE_POOL_TIMEOUT,
    echo=Constants.DATABASE_ECHO,
)
session_factory: async_sessionmaker[AsyncSession] = async_sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    pass


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """Provide an asynchronous database session generator.

    Yields:
        AsyncSession: An asynchronous database session.
    """

    async with session_factory() as session:
        try:
            yield session
        except Exception as e:
            await session.rollback()
            raise e
        finally:
            await session.close()
