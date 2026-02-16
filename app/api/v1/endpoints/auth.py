from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.database import get_db_session
from app.services.auth_service import AuthService
from app.schemas.auth_schemas import LoginRequest
from app.schemas.base_schemas import BaseResponse
from app.utils.auth import get_current_user
from app.schemas.user_schemas import UserResponse
from app.models.user import User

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


@router.get(
    path="/me",
    response_model=BaseResponse,
    summary="Get Current User",
    description="Retrieve the currently authenticated user's information.",
    responses={
        200: {"description": "Current user retrieved successfully"},
        401: {"description": "Unauthorized"},
    },
)
async def get_current_user_info(
    db: AsyncSession = Depends(dependency=get_db_session),
    current_user: User = Depends(get_current_user),
) -> BaseResponse:
    user_info: UserResponse = UserResponse.from_orm(current_user)
    return BaseResponse(
        message="Current user retrieved successfully", data=user_info.model_dump()
    )
