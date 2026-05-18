from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from uuid import UUID
from datetime import datetime


class EmbeddingModelInfo(BaseModel):
    id: Optional[UUID] = Field(None, description="UUID of the model")
    embedding_model_name: str = Field(..., description="Name of the embedding model")
    embedding_dimensions: int = Field(
        ..., description="Number of dimensions in the embedding vector"
    )
    created_at: Optional[datetime] = Field(None, description="Timestamp when created")
    updated_at: Optional[datetime] = Field(None, description="Timestamp when updated")
    deleted_at: Optional[datetime] = Field(None, description="Timestamp when deleted")

    model_config = ConfigDict(from_attributes=True)


class EmbeddingModelsResponse(BaseModel):
    available_models: list[EmbeddingModelInfo]

    model_config = ConfigDict(from_attributes=True)
