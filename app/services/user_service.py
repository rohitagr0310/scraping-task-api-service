from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import Result, func, select, update
from app.models.user import User
from app.schemas.user_schemas import (
    UserCreate,
    UserUpdate,
    UserResponse,
    AdminPasswordChange,
)
from app.utils.auth import get_password_hash
from fastapi import HTTPException
from typing import Any, Dict, Sequence, Tuple
from uuid import UUID


class UserService:
    def __init__(self, db: AsyncSession):
        self.db: AsyncSession = db

    async def get_user_by_id(self, user_id: UUID) -> UserResponse:
        result = await self.db.execute(
            select(User).where(User.id == user_id, User.deleted_at.is_(None))
        )
        user = result.scalar_one_or_none()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return UserResponse.from_orm(user)

    async def get_user_by_username(self, username: str) -> User:
        result: Result[Tuple[User]] = await self.db.execute(
            select(User).where(User.username == username, User.deleted_at.is_(None))
        )
        user = result.scalar_one_or_none()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return user

    async def get_users(
        self, page_number: int = 1, page_size: int = 100
    ) -> Dict[str, Any]:
        skip = (page_number - 1) * page_size
        limit = page_size

        # Get total count separately
        total_result = await self.db.execute(
            select(func.count()).select_from(User).where(User.deleted_at.is_(None))
        )
        total = total_result.scalar()
        page_metadata: Dict[str, int] = {
            "page_number": page_number,
            "total_pages": 0,
            "size": limit,
            "total": total,
        }
        page_metadata["total_pages"] = (total + limit - 1) // limit

        if page_number > page_metadata["total_pages"] and total > 0:
            from fastapi import HTTPException

            raise HTTPException(status_code=404, detail="Page not found")

        result: Result[Tuple[User]] = await self.db.execute(
            select(User).where(User.deleted_at.is_(None)).offset(skip).limit(limit)
        )
        users: Sequence[User] = result.scalars().all()
        data = [UserResponse.from_orm(user) for user in users]

        return {
            "data": data,
            "metadata": page_metadata,
        }

    async def create_user(self, user_data: UserCreate) -> UserResponse:
        # Check if username exists
        try:
            await self.get_user_by_username(user_data.username)
            raise HTTPException(status_code=400, detail="Username already registered")
        except HTTPException as e:
            if e.status_code != 404:
                raise

        hashed_password = get_password_hash(user_data.password)
        user = User(
            username=user_data.username,
            password_hash=hashed_password,
            role=user_data.role,
        )
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        return UserResponse.from_orm(user)

    async def update_user(self, user_id: UUID, user_data: UserUpdate) -> UserResponse:
        # Verify user exists
        result = await self.db.execute(
            select(User).where(User.id == user_id, User.deleted_at.is_(None))
        )
        user = result.scalar_one_or_none()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        update_data: Dict[str, Any] = user_data.model_dump(exclude_unset=True)
        if "password" in update_data:
            update_data["password_hash"] = get_password_hash(
                update_data.pop("password")
            )
        if update_data:
            await self.db.execute(
                update(User).where(User.id == user_id).values(**update_data)
            )
            await self.db.commit()
            await self.db.refresh(user)
        return UserResponse.from_orm(user)

    async def delete_user(
        self, user_id: UUID, current_user: UserResponse = None
    ) -> Dict:
        # Prevent admin from deleting themselves
        if current_user and str(user_id) == str(current_user.id):
            raise HTTPException(
                status_code=400, detail="Cannot delete your own admin account"
            )

        # Verify user exists
        result = await self.db.execute(
            select(User).where(User.id == user_id, User.deleted_at.is_(None))
        )
        user = result.scalar_one_or_none()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        await self.db.execute(
            update(User).where(User.id == user_id).values(deleted_at=func.now())
        )
        await self.db.commit()
        return {"message": "User deleted successfully", "user_id": str(user_id)}

    async def change_user_password(
        self, user_id: UUID, password_data: AdminPasswordChange
    ) -> Dict:
        # Verify user exists
        result = await self.db.execute(
            select(User).where(User.id == user_id, User.deleted_at.is_(None))
        )
        user = result.scalar_one_or_none()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        hashed_password = get_password_hash(password_data.new_password)
        await self.db.execute(
            update(User).where(User.id == user_id).values(password_hash=hashed_password)
        )
        await self.db.commit()
        return {"message": "Password changed successfully", "user_id": str(user_id)}
