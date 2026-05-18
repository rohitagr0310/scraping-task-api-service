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


async def blacklist_token(jti: str, user_id: str, db: AsyncSession) -> None:
    """Revoke a token by persisting its jti and user_id to the database."""
    # First, clean up old blacklisted tokens for this user (keep only last 10)
    await cleanup_old_blacklisted_tokens(user_id, db, keep_recent=10)

    entry = BlacklistedToken(jti=jti, user_id=user_id)
    db.add(entry)
    await db.commit()


async def cleanup_old_blacklisted_tokens(
    user_id: str, db: AsyncSession, keep_recent: int = 10
) -> None:
    """Clean up old blacklisted tokens for a user, keeping only the most recent N tokens."""

    # Get all blacklisted tokens for this user, ordered by blacklisted_at desc
    result = await db.execute(
        select(BlacklistedToken)
        .where(BlacklistedToken.user_id == user_id)
        .order_by(BlacklistedToken.blacklisted_at.desc())
    )
    tokens = result.scalars().all()

    # If we have more than keep_recent tokens, delete the older ones
    if len(tokens) >= keep_recent:
        tokens_to_delete = tokens[keep_recent:]
        for token in tokens_to_delete:
            await db.delete(token)
        await db.commit()


async def cleanup_expired_blacklisted_tokens(
    db: AsyncSession, days_old: int = 30
) -> int:
    """Clean up blacklisted tokens older than specified days. Returns number of deleted tokens."""
    from sqlalchemy import delete
    from datetime import datetime, timedelta

    cutoff_date = datetime.utcnow() - timedelta(days=days_old)

    result = await db.execute(
        delete(BlacklistedToken).where(BlacklistedToken.blacklisted_at < cutoff_date)
    )
    await db.commit()
    return result.rowcount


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
