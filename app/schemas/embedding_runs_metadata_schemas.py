from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from uuid import UUID


class EmbeddingRunsMetadataBase(BaseModel):
    started_at: datetime = Field(..., description="When the embedding run started")
    completed_at: Optional[datetime] = Field(
        None, description="When the embedding run completed"
    )
    total_attempted: int = Field(0, ge=0, description="Total number of items attempted")
    total_succeeded: int = Field(0, ge=0, description="Total number of items succeeded")
    total_failed: int = Field(0, ge=0, description="Total number of items failed")
    execution_time_seconds: Optional[float] = Field(
        None, ge=0, description="Total execution time in seconds"
    )
    items_per_minute: Optional[float] = Field(
        None, ge=0, description="Items processed per minute"
    )


class EmbeddingRunsMetadataResponse(EmbeddingRunsMetadataBase):
    id: UUID
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None

    class Config:
        from_attributes = True
