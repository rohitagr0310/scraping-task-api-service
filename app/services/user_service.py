from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import Result, select, update, delete
from app.models.user import User
from app.schemas.user_schemas import UserCreate, UserUpdate, UserResponse
from app.core.auth import get_password_hash
from fastapi import HTTPException
from typing import Any, Dict, List, Sequence, Tuple
from uuid import UUID


class UserService:
    def __init__(self, db: AsyncSession):
        self.db: AsyncSession = db

    async def get_user_by_id(self, user_id: UUID) -> User:
        user = await self.db.get(User, user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return user

    async def get_user_by_username(self, username: str) -> User:
        result: Result[Tuple[User]] = await self.db.execute(
            select(User).where(User.username == username, User.deleted_at is None)
        )
        user = result.scalar_one_or_none()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return user

    async def get_users(self, skip: int = 0, limit: int = 100) -> List[UserResponse]:
        result: Result[Tuple[User]] = await self.db.execute(
            select(User).offset(skip).limit(limit).where(User.deleted_at is None)
        )
        users: Sequence[User] = result.scalars().all()
        return [UserResponse.from_orm(user) for user in users]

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
        user: User = await self.get_user_by_id(user_id)
        update_data: Dict[str, Any] = user_data.dict(exclude_unset=True)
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

    async def delete_user(self, user_id: UUID) -> dict:
        await self.get_user_by_id(user_id)
        await self.db.execute(delete(User).where(User.id == user_id))
        await self.db.commit()
        return {"message": "User deleted successfully", "user_id": str(user_id)}
