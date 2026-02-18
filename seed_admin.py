#!/usr/bin/env python3
"""
Seed script to create an admin user.
"""

import asyncio
import os
from app.database.database import session_factory
from app.models.user import User
from app.utils.auth import get_password_hash
from sqlalchemy import select


def seed_admin():
    """Create an admin user if one doesn't exist."""
    asyncio.run(_seed_admin())


async def _seed_admin():
    """Async implementation of seed_admin."""
    async with session_factory() as session:
        # Check if admin user already exists
        result = await session.execute(
            select(User).where(User.username == "admin", User.deleted_at.is_(None))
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

        admin = User(username="admin", password_hash=hashed_password, role="admin")

        session.add(admin)
        await session.commit()
        await session.refresh(admin)

        print("Admin user created successfully!")
        print("Username: admin")
        print(f"Password: {admin_password}")


if __name__ == "__main__":
    seed_admin()
