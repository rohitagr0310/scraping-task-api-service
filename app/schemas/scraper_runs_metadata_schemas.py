from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from uuid import UUID


class ScraperRunsMetadataBase(BaseModel):
    tool_used: str = Field(..., min_length=1, max_length=100, description="Tool used for scraping")
    run_type: str = Field(..., min_length=1, max_length=50, description="Type of scraper run")
    started_at: datetime = Field(..., description="When the scraper run started")
    completed_at: Optional[datetime] = Field(None, description="When the scraper run completed")
    total_attempted: int = Field(0, ge=0, description="Total number of items attempted")
    total_succeeded: int = Field(0, ge=0, description="Total number of items succeeded")
    total_failed: int = Field(0, ge=0, description="Total number of items failed")
    execution_time_seconds: Optional[float] = Field(None, ge=0, description="Total execution time in seconds")
    items_per_minute: Optional[float] = Field(None, ge=0, description="Items processed per minute")


class ScraperRunsMetadataResponse(ScraperRunsMetadataBase):
    id: UUID
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None

    class Config:
        from_attributes = True
