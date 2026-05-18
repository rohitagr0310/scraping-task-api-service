#!/usr/bin/env python3
"""
Seed script to create an admin user.
"""

import asyncio
import os
from app.core.constants import EmbeddingConstants, RoleConstants
from app.database.database import session_factory
from app.models.user import User
from app.models.embedding_model import EmbeddingModels
from app.utils.auth import get_password_hash
from sqlalchemy import select


async def _seed_admin():
    """Async implementation of seed_admin."""
    async with session_factory() as session:
        # Check if admin user already exists
        result = await session.execute(
            select(User).where(
                User.username == RoleConstants.ADMIN, User.deleted_at.is_(None)
            )
        )
        admin_user = result.scalar_one_or_none()

        if admin_user:
            print("Admin user already exists.")
            return

        # Create admin user
        admin_password = os.getenv(
            "ADMIN_PASSWORD", "admin123"
        )  # Default password, should be changed
        hashed_password = get_password_hash(admin_password)

        admin = User(
            username="admin", password_hash=hashed_password, role=RoleConstants.ADMIN
        )

        session.add(admin)
        await session.commit()
        await session.refresh(admin)

        print("Admin user created successfully!")
        print("Username: admin")
        print(f"Password: {admin_password}")


async def _seed_embedding_model():
    """Seed an initial embedding model."""
    async with session_factory() as session:
        # Check if the default embedding model already exists
        result = await session.execute(
            select(EmbeddingModels).where(
                EmbeddingModels.embedding_model_name == EmbeddingConstants.MODEL_NAME,
                EmbeddingModels.deleted_at.is_(None),
            )
        )
        existing_model = result.scalar_one_or_none()

        if existing_model:
            print("Default embedding model already exists.")
            return

        # Create the default embedding model
        model = EmbeddingModels(
            embedding_model_name=EmbeddingConstants.MODEL_NAME,
            embedding_dimensions=EmbeddingConstants.MODEL_DIMENSIONS,
        )

        session.add(model)
        await session.commit()
        await session.refresh(model)

        print("Default embedding model seeded successfully!")


if __name__ == "__main__":

    async def _main():
        await _seed_admin()
        await _seed_embedding_model()

    asyncio.run(_main())
