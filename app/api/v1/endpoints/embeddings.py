from fastapi import APIRouter, Depends

from app.services.embedding_service import trigger_embeddings_task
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

    result = trigger_embeddings_task()
    return BaseResponse(
        message="Embeddings generation triggered successfully", data=result
    )
