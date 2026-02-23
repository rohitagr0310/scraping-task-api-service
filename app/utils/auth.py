from datetime import datetime, timedelta
from typing import Optional
import uuid
from fastapi.security import HTTPBearer
from jose import jwt, JWTError, ExpiredSignatureError
from passlib.context import CryptContext
from fastapi import HTTPException, Request, status, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User
from app.models.blacklisted_token import BlacklistedToken
from app.core.config import Configs
from app.schemas.auth_schemas import Token

config = Configs()

pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")
security = HTTPBearer()


async def blacklist_token(jti: str, db: AsyncSession) -> None:
    """Revoke a token by persisting its jti to the database."""
    entry = BlacklistedToken(jti=jti)
    db.add(entry)
    await db.commit()


async def is_token_blacklisted(jti: str, db: AsyncSession) -> bool:
    """Return True if the given jti has been revoked (DB check)."""
    result = await db.execute(
        select(BlacklistedToken).where(BlacklistedToken.jti == jti)
    )
    return result.scalar_one_or_none() is not None


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire, "jti": str(uuid.uuid4())})
    encoded_jwt = jwt.encode(to_encode, config.SECRET_KEY, algorithm=config.ALGORITHM)
    return encoded_jwt


async def get_current_user(
    request: Request,
    credentials: Optional[Token] = Depends(security),
) -> User:
    """
    Get the current authenticated user from request.state.
    The credentials parameter is only for Swagger UI documentation (shows lock icon).
    The actual authentication is done by AuthMiddleware.
    """
    return request.state.user


async def get_current_admin_user(
    current_user: User = Depends(get_current_user),
) -> User:
    if current_user.role != config.ADMIN_ROLE:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions. Only admins can access this resource.",
        )
    return current_user


def decode_access_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, config.SECRET_KEY, algorithms=[config.ALGORITHM])
        return payload
    except ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
            headers={"WWW-Authenticate": "Bearer"},
        )
