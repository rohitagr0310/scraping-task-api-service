from fastapi import APIRouter, Depends

from app.services.embedding_models_service import EmbeddingService
from app.database.database import get_db_session
from app.core.responses import COMMON_RESPONSES
from app.schemas.base_schemas import BaseResponse
from app.utils.auth import get_current_admin_user

router = APIRouter()


@router.post(
    "/trigger",
    response_model=BaseResponse,
    summary="Trigger Embeddings Generation",
    description="""Manually trigger the generation of product embeddings.
    This will enqueue a Celery task to process the embeddings in the background.""",
    responses=COMMON_RESPONSES,
)
def trigger_embeddings(current_user=Depends(get_current_admin_user)) -> BaseResponse:
    """Manually enqueue the product embeddings generation Celery task."""

    embedding_service = EmbeddingService(
        db=None
    )  # Pass None since we don't need DB for this operation
    result = embedding_service.trigger_embeddings_task()
    return BaseResponse(
        message="Embeddings generation triggered successfully", data=result
    )


@router.get(
    "/list-models",
    response_model=BaseResponse,
    summary="List Available Embedding Models",
    description="""Retrieve a list of available embedding models that can be used for generating product embeddings.""",
    responses=COMMON_RESPONSES,
)
async def list_embedding_models(
    current_user=Depends(get_current_admin_user), db=Depends(get_db_session)
) -> BaseResponse:
    """List available embedding models."""
    embedding_service = EmbeddingService(db=db)
    available_models = await embedding_service.list_available_models()

    return BaseResponse(
        message="Available embedding models retrieved successfully",
        data=available_models.model_dump(),
    )
