from typing import List
from fastapi import APIRouter, Depends, Path, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database.database import get_db_session
from app.services.change_preference_log_service import ChangePreferenceLogService
from app.schemas.change_preference_log_schemas import ChangePreferenceLogResponse
from app.schemas.base_schemas import BaseResponse
from uuid import UUID
from app.core.auth import get_current_admin_user
from app.schemas.user_schemas import UserResponse
from app.models.products import Products

router = APIRouter()


@router.get(
    path="/",
    response_model=BaseResponse,
    summary="Get Change Preference Logs",
    description="Retrieve a paginated list of change preference logs - Admin only",
    responses={
        200: {"description": "Logs retrieved successfully"},
        401: {"description": "Unauthorized"},
        403: {"description": "Forbidden"},
    },
)
async def read_change_preference_logs(
    skip: int = Query(0, ge=0, description="Number of records to skip for pagination"),
    limit: int = Query(
        100, ge=1, le=100, description="Maximum number of records to return"
    ),
    db: AsyncSession = Depends(get_db_session),
    current_user: UserResponse = Depends(get_current_admin_user),
) -> BaseResponse:
    """Get all change preference logs - Admin only"""
    service = ChangePreferenceLogService(db)
    logs: List[ChangePreferenceLogResponse] = await service.get_change_preference_logs(
        skip=skip, limit=limit
    )
    return BaseResponse(
        message="Change preference logs retrieved successfully",
        data=[log.model_dump() for log in logs],
    )


@router.get(
    path="/{log_id}",
    response_model=BaseResponse,
    summary="Get Change Preference Log by ID",
    description="Retrieve a specific change preference log by its ID - Admin only",
    responses={
        200: {"description": "Log retrieved successfully"},
        401: {"description": "Unauthorized"},
        403: {"description": "Forbidden"},
        404: {"description": "Log not found"},
    },
)
async def read_change_preference_log(
    log_id: UUID,
    db: AsyncSession = Depends(get_db_session),
    current_user: UserResponse = Depends(get_current_admin_user),
) -> BaseResponse:
    """Get a specific change preference log - Admin only"""
    service = ChangePreferenceLogService(db)
    log: ChangePreferenceLogResponse = await service.get_change_preference_log_by_id(
        log_id
    )
    return BaseResponse(
        message="Change preference log retrieved successfully", data=log.model_dump()
    )


@router.get(
    path="/product/{product_id}",
    response_model=BaseResponse,
    summary="Get Change Preference Logs for Product",
    description="Retrieve all change preference logs for a specific product - Admin only",
    responses={
        200: {"description": "Logs retrieved successfully"},
        401: {"description": "Unauthorized"},
        403: {"description": "Forbidden"},
        404: {"description": "Product not found"},
    },
)
async def read_change_preference_logs_for_product(
    product_id: UUID = Path(..., description="ID of the product to retrieve logs for"),
    skip: int = Query(0, ge=0, description="Number of records to skip for pagination"),
    limit: int = Query(
        100, ge=1, le=100, description="Maximum number of records to return"
    ),
    db: AsyncSession = Depends(get_db_session),
    current_user: UserResponse = Depends(get_current_admin_user),
) -> BaseResponse:
    """Get all change preference logs for a specific product - Admin only"""
    # Check if product exists
    product_result = await db.execute(
        select(Products).where(Products.id == product_id, Products.deleted_at.is_(None))
    )
    product = product_result.scalar_one_or_none()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    service = ChangePreferenceLogService(db)
    logs: List[
        ChangePreferenceLogResponse
    ] = await service.get_change_preference_logs_for_product(
        product_id=product_id, skip=skip, limit=limit
    )
    return BaseResponse(
        message="Change preference logs for product retrieved successfully",
        data=[log.model_dump() for log in logs],
    )
