from typing import Dict, List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.database import get_db_session
from app.services.activity_log_service import ActivityLogService
from app.schemas.activity_log_schemas import ActivityLogUpdate, ActivityLogResponse
from app.schemas.base_schemas import BaseResponse
from app.core.responses import ADMIN_RESPONSES, ADMIN_CRUD_RESPONSES
from uuid import UUID
from app.utils.auth import get_current_admin_user
from app.schemas.user_schemas import UserResponse

router = APIRouter()


@router.get(
    path="/",
    response_model=BaseResponse,
    summary="Get Activity Logs",
    description="Retrieve a list of activity logs - Admin only",
    responses=ADMIN_RESPONSES,
)
async def read_activity_logs(
    page_number: int = Query(1, ge=1, description="Page number for pagination"),
    page_size: int = Query(
        100, ge=1, le=100, description="Number of activity logs per page"
    ),
    db: AsyncSession = Depends(get_db_session),
    current_user: UserResponse = Depends(get_current_admin_user),
) -> BaseResponse:
    """Get all activity logs - Admin only"""
    service = ActivityLogService(db)

    logs: Dict[
        List[ActivityLogResponse], Dict[str, int]
    ] = await service.get_activity_logs(page_number=page_number, page_size=page_size)

    return BaseResponse(
        message="Activity logs retrieved successfully",
        data=logs["data"],
        metadata=logs["metadata"],
    )


@router.get(
    path="/{activity_log_id}",
    response_model=BaseResponse,
    summary="Get Activity Log by ID",
    description="Retrieve an activity log by ID - Admin only",
    responses=ADMIN_CRUD_RESPONSES,
)
async def read_activity_log(
    activity_log_id: UUID,
    db: AsyncSession = Depends(get_db_session),
    current_user: UserResponse = Depends(get_current_admin_user),
) -> BaseResponse:
    """Get a specific activity log - Admin only"""
    service = ActivityLogService(db)
    log: ActivityLogResponse = await service.get_activity_log_by_id(activity_log_id)
    return BaseResponse(
        message="Activity log retrieved successfully", data=log.model_dump()
    )


@router.put(
    path="/{activity_log_id}",
    response_model=BaseResponse,
    summary="Update Activity Log",
    description="Update an activity log by ID - Admin only",
    responses=ADMIN_CRUD_RESPONSES,
)
async def update_activity_log(
    activity_log_id: UUID,
    log_data: ActivityLogUpdate,
    db: AsyncSession = Depends(get_db_session),
    current_user: UserResponse = Depends(get_current_admin_user),
) -> BaseResponse:
    """Update an activity log - Admin only"""
    service = ActivityLogService(db)
    log: ActivityLogResponse = await service.update_activity_log(
        activity_log_id, log_data
    )
    return BaseResponse(
        message="Activity log updated successfully", data=log.model_dump()
    )
