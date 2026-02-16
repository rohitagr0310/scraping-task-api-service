from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from uuid import UUID


class ChangePreferenceLogBase(BaseModel):
    product_id: UUID = Field(..., description="Product ID")
    old_preferred_tool: Optional[str] = Field(None, min_length=1, max_length=100, description="Previously preferred tool")
    new_preferred_tool: str = Field(..., min_length=1, max_length=100, description="Newly preferred tool")
    changed_by: Optional[UUID] = Field(None, description="User who made the change")


class ChangePreferenceLogUpdate(BaseModel):
    product_id: Optional[UUID] = Field(None, description="Product ID")
    old_preferred_tool: Optional[str] = Field(None, min_length=1, max_length=100, description="Previously preferred tool")
    new_preferred_tool: Optional[str] = Field(None, min_length=1, max_length=100, description="Newly preferred tool")
    changed_by: Optional[UUID] = Field(None, description="User who made the change")


class ChangePreferenceLogResponse(ChangePreferenceLogBase):
    id: UUID
    changed_at: datetime
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None

    class Config:
        from_attributes = True
