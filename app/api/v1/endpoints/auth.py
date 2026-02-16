from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.database import get_db_session
from app.services.auth_service import AuthService
from app.schemas.auth_schemas import LoginRequest
from app.schemas.base_schemas import BaseResponse
from app.core.responses import PUBLIC_RESPONSES, COMMON_RESPONSES
from app.utils.auth import get_current_user
from app.schemas.user_schemas import UserResponse
from app.models.user import User

router = APIRouter()


@router.post(
    path="/login",
    response_model=BaseResponse,
    summary="User Login",
    description="Authenticate a user with email and password, returning an access token.",
    responses=PUBLIC_RESPONSES,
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
    responses=COMMON_RESPONSES,
)
async def get_current_user_info(
    db: AsyncSession = Depends(dependency=get_db_session),
    current_user: User = Depends(get_current_user),
) -> BaseResponse:
    user_info: UserResponse = UserResponse.from_orm(current_user)
    return BaseResponse(
        message="Current user retrieved successfully", data=user_info.model_dump()
    )


@router.post(
    path="/refresh-token",
    response_model=BaseResponse,
    summary="Refresh Access Token",
    description="Refresh the access token for the currently authenticated user.",
    responses=COMMON_RESPONSES,
)
async def refresh_token(
    db: AsyncSession = Depends(dependency=get_db_session),
    authorization: str = Header(..., alias="Authorization"),
) -> BaseResponse:
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid auth header"
        )
    refresh_token = authorization.split(" ", 1)[1]
    auth_service = AuthService(db=db)
    new_token: dict[str, str] = await auth_service.refresh_token(
        refresh_token=refresh_token
    )
    return BaseResponse(message="Token refreshed successfully", data=new_token)
