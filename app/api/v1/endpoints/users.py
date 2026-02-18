from typing import Dict, Any
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.database import get_db_session
from app.services.user_service import UserService
from app.schemas.user_schemas import (
    UserCreate,
    UserUpdate,
    UserResponse,
    AdminPasswordChange,
)
from app.schemas.base_schemas import BaseResponse
from app.core.responses import ADMIN_RESPONSES, ADMIN_CRUD_RESPONSES
from uuid import UUID
from app.utils.auth import get_current_admin_user

router = APIRouter()


@router.get(
    path="/",
    response_model=BaseResponse,
    summary="Get Users",
    description="Retrieve a list of users with pagination - Admin only",
    responses=ADMIN_RESPONSES,
)
async def read_users(
    page_number: int = Query(1, ge=1, description="Page number for pagination"),
    page_size: int = Query(100, ge=1, le=100, description="Number of users per page"),
    db: AsyncSession = Depends(get_db_session),
    current_user: UserResponse = Depends(get_current_admin_user),
) -> BaseResponse:
    """Get all users - Admin only (enforced by middleware)"""
    user_service = UserService(db)
    users: Dict[str, Any] = await user_service.get_users(
        page_number=page_number, page_size=page_size
    )
    return BaseResponse(
        message="Users retrieved successfully",
        data=[user.model_dump() for user in users["data"]],
        metadata=users["metadata"],
    )


@router.post(
    path="/",
    response_model=BaseResponse,
    summary="Create User",
    description="Create a new user - Admin only",
    responses={
        **ADMIN_CRUD_RESPONSES,
        400: {"description": "Username already registered"},
    },
)
async def create_user(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db_session),
    current_user: UserResponse = Depends(get_current_admin_user),
) -> BaseResponse:
    """Create a new user - Admin only (enforced by middleware)"""
    user_service = UserService(db)
    user: UserResponse = await user_service.create_user(user_data)
    return BaseResponse(message="User created successfully", data=user.model_dump())


@router.get(
    path="/{user_id}",
    response_model=BaseResponse,
    summary="Get User by ID",
    description="Retrieve a user by ID - Admin only",
    responses=ADMIN_CRUD_RESPONSES,
)
async def read_user(
    user_id: UUID,
    db: AsyncSession = Depends(get_db_session),
    current_user: UserResponse = Depends(get_current_admin_user),
) -> BaseResponse:
    """Get a specific user - Admin only (enforced by middleware)"""
    user_service = UserService(db)
    user: UserResponse = await user_service.get_user_by_id(user_id)
    return BaseResponse(message="User retrieved successfully", data=user.model_dump())


@router.put(
    path="/{user_id}",
    response_model=BaseResponse,
    summary="Update User",
    description="Update a user by ID - Admin only",
    responses=ADMIN_CRUD_RESPONSES,
)
async def update_user(
    user_id: UUID,
    user_data: UserUpdate,
    db: AsyncSession = Depends(get_db_session),
    current_user: UserResponse = Depends(get_current_admin_user),
) -> BaseResponse:
    """Update a user - Admin only (enforced by middleware)"""
    user_service = UserService(db)
    user: UserResponse = await user_service.update_user(user_id, user_data)
    return BaseResponse(message="User updated successfully", data=user.model_dump())


@router.put(
    path="/{user_id}/change-password",
    response_model=BaseResponse,
    summary="Change User Password",
    description="Change password for a user - Admin only",
    responses=ADMIN_CRUD_RESPONSES,
)
async def change_user_password(
    user_id: UUID,
    password_data: AdminPasswordChange,
    db: AsyncSession = Depends(get_db_session),
    current_user: UserResponse = Depends(get_current_admin_user),
) -> BaseResponse:
    """Change password for a user - Admin only (enforced by middleware)"""
    user_service = UserService(db)
    result: Dict = await user_service.change_user_password(user_id, password_data)
    return BaseResponse(message=result["message"], data=None)


@router.delete(
    path="/{user_id}",
    response_model=BaseResponse,
    description="Delete a user by ID - Admin only",
    responses={
        **ADMIN_CRUD_RESPONSES,
        400: {"description": "Cannot delete your own admin account"},
    },
)
async def delete_user(
    user_id: UUID,
    db: AsyncSession = Depends(get_db_session),
    current_user: UserResponse = Depends(get_current_admin_user),
) -> BaseResponse:
    """Delete a user - Admin only (enforced by middleware)"""
    user_service = UserService(db)
    result: Dict = await user_service.delete_user(user_id, current_user=current_user)
    return BaseResponse(message=result["message"], data=None)
