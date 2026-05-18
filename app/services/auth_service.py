from typing import Literal, Tuple, Dict
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import Result, select
from app.models.user import User
from app.utils.auth import decode_access_token, verify_password, create_access_token
from app.schemas.auth_schemas import LoginRequest
from fastapi import HTTPException, status
from datetime import timedelta
from app.core.config import Configs

config = Configs()


class AuthService:
    def __init__(self, db: AsyncSession):
        self.db: AsyncSession = db

    async def login(self, login_data: LoginRequest) -> Dict[str, str] | Literal[False]:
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

        # long lived refresh token
        refresh_token_expires = timedelta(days=config.REFRESH_TOKEN_EXPIRE_DAYS)
        refresh_token = create_access_token(
            data={"sub": user.username, "type": "refresh"},
            expires_delta=refresh_token_expires,
        )
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
        }

    async def refresh_token(self, refresh_token: str) -> Dict[str, str]:
        """
        Accept a refresh token (not current_user). Validate it (signature + expiry)
        and issue a new access token and a new refresh token.
        """
        # decode/verify refresh token using your existing JWT utils (ensure it's a refresh token)

        payload = decode_access_token(refresh_token)
        if payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token"
            )

        username = payload.get("sub")
        user: Result[Tuple[User]] = await self.db.execute(
            select(User).where(User.username == username)
        )
        user = user.scalar_one_or_none()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found"
            )

        access_token_expires = timedelta(minutes=config.ACCESS_TOKEN_EXPIRE_MINUTES)
        new_access_token = create_access_token(
            data={"sub": user.username, "type": "access"},
            expires_delta=access_token_expires,
        )

        return {
            "access_token": new_access_token,
            "token_type": "bearer",
        }
