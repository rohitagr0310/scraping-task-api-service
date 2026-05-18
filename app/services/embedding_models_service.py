from typing import Dict
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.celery_app import celery_app
from app.models.embedding_model import EmbeddingModels
from app.schemas.embedding_models_schemas import EmbeddingModelsResponse


class EmbeddingService:
    """Service class for handling embedding-related operations."""

    def __init__(self, db: AsyncSession):
        self.db: AsyncSession = db

    def trigger_embeddings_task(self) -> Dict[str, str]:
        """Send the generate_product_embeddings task to Celery and return task metadata."""
        async_result = celery_app.send_task("app.tasks.generate_product_embeddings")
        # async_result is an AsyncResult-like object with an id attribute
        task_id = getattr(async_result, "id", None)
        return {"task_id": task_id}

    async def list_available_models(self) -> Dict[str, list]:
        """Return a list of available embedding models."""
        # In a real implementation, this might query a database or an external service
        result = await self.db.execute(select(EmbeddingModels))

        available_models = result.scalars().all()
        # Return a Pydantic response model built from ORM instances
        # `EmbeddingModelsResponse` has `from_attributes=True` so it can read ORM attributes
        response = EmbeddingModelsResponse(available_models=available_models)
        return response
