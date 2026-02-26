from typing import Dict, Any
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.database import get_db_session
from app.services.embedding_runs_metadata_service import EmbeddingRunsMetadataService
from app.schemas.embedding_runs_metadata_schemas import EmbeddingRunsMetadataResponse
from app.schemas.base_schemas import BaseResponse
from app.core.responses import ADMIN_RESPONSES
from app.utils.auth import get_current_admin_user
from app.schemas.user_schemas import UserResponse

router = APIRouter()


@router.get(
    path="/{run_id}",
    response_model=BaseResponse,
    summary="Get Embedding Run Metadata",
    description="Retrieve metadata for a specific embedding run - Admin only",
    responses=ADMIN_RESPONSES,
)
async def read_embedding_run_metadata(
    run_id: str,
    db: AsyncSession = Depends(get_db_session),
    current_user: UserResponse = Depends(get_current_admin_user),
) -> BaseResponse:
    service = EmbeddingRunsMetadataService(db)
    run_metadata: EmbeddingRunsMetadataResponse = (
        await service.get_embedding_run_metadata(run_id)
    )
    return BaseResponse(
        message="Embedding run metadata retrieved successfully",
        data=run_metadata.model_dump(),
    )


@router.get(
    path="/",
    response_model=BaseResponse,
    summary="Get Embedding Runs",
    description="Retrieve a list of embedding runs metadata - Admin only",
    responses=ADMIN_RESPONSES,
)
async def read_embedding_runs(
    page_number: int = Query(1, ge=1, description="Page number for pagination"),
    page_size: int = Query(100, ge=1, le=100, description="Number of runs per page"),
    db: AsyncSession = Depends(get_db_session),
    current_user: UserResponse = Depends(get_current_admin_user),
) -> BaseResponse:
    service = EmbeddingRunsMetadataService(db)
    runs: Dict[str, Any] = await service.get_embedding_runs(
        page_number=page_number, page_size=page_size
    )
    return BaseResponse(
        message="Embedding runs retrieved successfully",
        data=[run.model_dump() for run in runs["data"]],
        metadata=runs["metadata"],
    )
