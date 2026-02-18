from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime
from uuid import UUID


class ActivityLogBase(BaseModel):
    tool_used: str = Field(
        ..., min_length=1, max_length=100, description="The tool used for the activity"
    )
    activity_type: str = Field(
        ..., min_length=1, max_length=50, description="Type of activity performed"
    )
    product: Optional[Dict[str, Any]] = Field(
        None, description="Product data associated with the activity"
    )
    product_url: Optional[str] = Field(None, description="URL of the product")
    retry_count: int = Field(0, ge=0, le=10, description="Number of retry attempts")
    human_review_flag: bool = Field(
        False, description="Flag indicating if human review is required"
    )
    run_id: Optional[UUID] = Field(None, description="ID of the scraper run")


class ActivityLogUpdate(BaseModel):
    tool_used: Optional[str] = Field(
        None, min_length=1, max_length=100, description="The tool used for the activity"
    )
    activity_type: Optional[str] = Field(
        None, min_length=1, max_length=50, description="Type of activity performed"
    )
    product: Optional[Dict[str, Any]] = Field(
        None, description="Product data associated with the activity"
    )
    product_url: Optional[str] = Field(None, description="URL of the product")
    retry_count: Optional[int] = Field(
        None, ge=0, le=10, description="Number of retry attempts"
    )
    human_review_flag: Optional[bool] = Field(
        None, description="Flag indicating if human review is required"
    )
    run_id: Optional[UUID] = Field(None, description="ID of the scraper run")


class ActivityLogResponse(ActivityLogBase):
    id: UUID
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None

    class Config:
        from_attributes = True
