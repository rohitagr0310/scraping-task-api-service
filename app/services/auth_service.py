from typing import Literal, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import Result, select
from app.models.user import User
from app.utils.auth import verify_password, create_access_token
from app.schemas.auth_schemas import LoginRequest
from fastapi import HTTPException, status
from datetime import timedelta
from app.core.config import Configs

config = Configs()


class AuthService:
    def __init__(self, db: AsyncSession):
        self.db: AsyncSession = db

    async def login(self, login_data: LoginRequest) -> dict[str, str] | Literal[False]:
        user: Result[Tuple[User]] = await self.db.execute(
            select(User).where(User.username == login_data.username)
        )
        user = user.scalar_one_or_none()

        if not user or not verify_password(login_data.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
                headers={"WWW-Authenticate": "Bearer"},
            )

        access_token_expires = timedelta(minutes=config.ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(
            data={"sub": user.username}, expires_delta=access_token_expires
        )
        return {"access_token": access_token, "token_type": "bearer"}
