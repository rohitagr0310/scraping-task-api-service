from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime
from uuid import UUID


class ActivityLogBase(BaseModel):
    tool_used: str
    activity_type: str
    product: Optional[Dict[str, Any]] = None
    product_url: Optional[str] = None
    retry_count: int = 0
    human_review_flag: bool = False
    run_id: Optional[UUID] = None


class ActivityLogUpdate(BaseModel):
    tool_used: Optional[str] = None
    activity_type: Optional[str] = None
    product: Optional[Dict[str, Any]] = None
    product_url: Optional[str] = None
    retry_count: Optional[int] = None
    human_review_flag: Optional[bool] = None
    run_id: Optional[UUID] = None


class ActivityLogResponse(ActivityLogBase):
    id: UUID
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None

    class Config:
        from_attributes = True
