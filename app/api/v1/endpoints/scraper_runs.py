from typing import Dict, Any
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.database import get_db_session
from app.services.scraper_runs_metadata_service import ScraperRunsMetadataService
from app.schemas.scraper_runs_metadata_schemas import ScraperRunsMetadataResponse
from app.schemas.base_schemas import BaseResponse
from app.core.responses import ADMIN_RESPONSES
from app.utils.auth import get_current_admin_user
from app.schemas.user_schemas import UserResponse

router = APIRouter()


@router.get(
    path="/",
    response_model=BaseResponse,
    summary="Get Scraper Runs",
    description="Retrieve a list of scraper runs metadata - Admin only",
    responses=ADMIN_RESPONSES,
)
async def read_scraper_runs(
    page_number: int = Query(1, ge=1, description="Page number for pagination"),
    page_size: int = Query(
        100, ge=1, le=100, description="Number of scraper runs per page"
    ),
    db: AsyncSession = Depends(get_db_session),
    current_user: UserResponse = Depends(get_current_admin_user),
) -> BaseResponse:
    """Get all scraper runs metadata - Admin only"""
    service = ScraperRunsMetadataService(db)
    runs: Dict[str, Any] = await service.get_scraper_runs(
        page_number=page_number, page_size=page_size
    )
    return BaseResponse(
        message="Scraper runs retrieved successfully",
        data=[run.model_dump() for run in runs["data"]],
        metadata=runs["metadata"],
    )
