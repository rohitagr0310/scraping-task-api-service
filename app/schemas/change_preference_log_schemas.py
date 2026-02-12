from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from uuid import UUID


class ChangePreferenceLogBase(BaseModel):
    product_id: UUID
    old_preferred_tool: Optional[str] = None
    new_preferred_tool: str
    changed_by: Optional[UUID] = None


class ChangePreferenceLogUpdate(BaseModel):
    product_id: Optional[UUID] = None
    old_preferred_tool: Optional[str] = None
    new_preferred_tool: Optional[str] = None
    changed_by: Optional[UUID] = None


class ChangePreferenceLogResponse(ChangePreferenceLogBase):
    id: UUID
    changed_at: datetime
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None

    class Config:
        from_attributes = True
