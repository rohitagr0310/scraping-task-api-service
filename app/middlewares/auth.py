from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
from starlette.responses import Response
from app.models.user import User
from app.utils.auth import decode_access_token, is_token_blacklisted
from sqlalchemy import select
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.constants import MiddlewareConstants
from app.database.database import get_db_session


class AuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:

        # Skip authentication for public routes (e.g., login, refresh-token)
        public_paths = MiddlewareConstants.PUBLIC_PATHS
        public_prefixes = MiddlewareConstants.PUBLIC_PREFIXES
        path = request.url.path
        if path in public_paths or any(path.startswith(p) for p in public_prefixes):
            return await call_next(request)

        try:
            auth_header = request.headers.get("Authorization")
            if not auth_header or not auth_header.startswith("Bearer "):
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Not authenticated",
                    headers={"WWW-Authenticate": "Bearer"},
                )
            token = auth_header.split(" ")[1]

            payload = decode_access_token(token)

            jti = payload.get("jti")
            username = payload.get("sub")
            if not username:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid token",
                    headers={"WWW-Authenticate": "Bearer"},
                )

            # Single DB session: check blacklist + fetch user
            db_gen = get_db_session()
            db = await db_gen.__anext__()
            try:
                if jti and await is_token_blacklisted(jti, db):
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="Token has been revoked",
                        headers={"WWW-Authenticate": "Bearer"},
                    )

                result = await db.execute(select(User).where(User.username == username))
                user = result.scalar_one_or_none()
                if not user or user.deleted_at is not None:
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="User not found or inactive",
                        headers={"WWW-Authenticate": "Bearer"},
                    )
                request.state.user = user
            finally:
                await db_gen.aclose()

            response = await call_next(request)
            return response
        except HTTPException as exc:
            # Format HTTPException responses to match global exception handler format
            return JSONResponse(
                status_code=exc.status_code,
                content={"message": exc.detail, "data": None, "metadata": None},
                headers=exc.headers,
            )
