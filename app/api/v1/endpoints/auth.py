from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.database import get_db_session
from app.services.auth_service import AuthService
from app.schemas.auth_schemas import LoginRequest
from app.schemas.base_schemas import BaseResponse

router = APIRouter()


@router.post(
    path="/login",
    response_model=BaseResponse,
    summary="User Login",
    description="Authenticate a user with email and password, returning an access token.",
    responses={
        200: {"description": "Login successful, token returned"},
        401: {"description": "Invalid credentials"},
        422: {"description": "Validation error"},
    },
)
async def login(
    login_data: LoginRequest, db: AsyncSession = Depends(dependency=get_db_session)
) -> BaseResponse:
    auth_service = AuthService(db=db)
    token: dict[str, str] = await auth_service.login(login_data=login_data)
    return BaseResponse(message="Login successful", data=token)
