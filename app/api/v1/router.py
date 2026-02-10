from fastapi import APIRouter

from app.api.v1.endpoints.auth import router as auth_router
from app.api.v1.endpoints.users import router as users_router


routers = APIRouter()

# Include auth router
routers.include_router(auth_router, prefix="/auth", tags=["auth"])

# Include users router
routers.include_router(users_router, prefix="/users", tags=["users"])
