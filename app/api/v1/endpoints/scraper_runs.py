from typing import List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.database import get_db_session
from app.services.scraper_runs_metadata_service import ScraperRunsMetadataService
from app.schemas.scraper_runs_metadata_schemas import ScraperRunsMetadataResponse
from app.schemas.base_schemas import BaseResponse
from app.core.auth import get_current_admin_user
from app.schemas.user_schemas import UserResponse

router = APIRouter()


@router.get(
    path="/",
    response_model=BaseResponse,
    summary="Get Scraper Runs",
    description="Retrieve a list of scraper runs metadata - Admin only",
    responses={
        200: {"description": "Scraper runs retrieved successfully"},
        401: {"description": "Unauthorized"},
        403: {"description": "Forbidden"},
    },
)
async def read_scraper_runs(
    skip: int = Query(0, ge=0, description="Number of runs to skip for pagination"),
    limit: int = Query(
        100, ge=1, le=100, description="Maximum number of runs to return"
    ),
    db: AsyncSession = Depends(get_db_session),
    current_user: UserResponse = Depends(get_current_admin_user),
) -> BaseResponse:
    """Get all scraper runs metadata - Admin only"""
    service = ScraperRunsMetadataService(db)
    runs: List[ScraperRunsMetadataResponse] = await service.get_scraper_runs(
        skip=skip, limit=limit
    )
    return BaseResponse(
        message="Scraper runs retrieved successfully",
        data=[run.model_dump() for run in runs],
    )
