from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from uuid import UUID


class ScraperRunsMetadataBase(BaseModel):
    tool_used: str
    run_type: str
    started_at: datetime
    completed_at: Optional[datetime] = None
    total_attempted: int = 0
    total_succeeded: int = 0
    total_failed: int = 0
    execution_time_seconds: Optional[float] = None
    items_per_minute: Optional[float] = None


class ScraperRunsMetadataResponse(ScraperRunsMetadataBase):
    id: UUID
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None

    class Config:
        from_attributes = True
