from typing import Any
from fastapi import Request, HTTPException, Response, status
from starlette.middleware.base import BaseHTTPMiddleware
from jose import JWTError, jwt
from sqlalchemy import select
from app.models.user import User
from app.database.database import session_factory
from app.core.config import Configs

configs = Configs()


class AdminAuthorizationMiddleware(BaseHTTPMiddleware):
    """Middleware to ensure only admins can access user management endpoints"""

    async def dispatch(self, request: Request, call_next) -> Response:
        # Check if the path is a user management endpoint
        path = request.url.path

        # Skip middleware for non-user-management endpoints
        if not path.startswith(f"{configs.API_V1_STR}/users"):
            return await call_next(request)

        # For /users endpoints, check admin role
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Not authenticated",
                headers={"WWW-Authenticate": "Bearer"},
            )

        token = auth_header.split(" ")[1]

        try:
            payload: dict[str, Any] = jwt.decode(
                token, configs.SECRET_KEY, algorithms=[configs.ALGORITHM]
            )
            username: str = payload.get("sub")
            if username is None:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Could not validate credentials",
                    headers={"WWW-Authenticate": "Bearer"},
                )
        except JWTError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )

        # Check user role
        async with session_factory() as db:
            result = await db.execute(select(User).where(User.username == username))
            user = result.scalar_one_or_none()

            if not user:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found"
                )

            if user.deleted_at is not None:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST, detail="Inactive user"
                )

            if user.role != "admin":
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Not enough permissions. Only admins can manage users.",
                )

        return await call_next(request)
