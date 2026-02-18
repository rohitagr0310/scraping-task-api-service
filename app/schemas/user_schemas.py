from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from uuid import UUID


class UserBase(BaseModel):
    username: str = Field(
        ..., min_length=1, max_length=50, description="Unique username"
    )
    role: str = Field(default="user", pattern="^(admin|user)$", description="User role")


class UserCreate(UserBase):
    password: str = Field(
        ..., min_length=8, description="User password (minimum 8 characters)"
    )


class UserUpdate(BaseModel):
    username: Optional[str] = Field(
        None, min_length=1, max_length=50, description="Unique username"
    )
    password: Optional[str] = Field(
        None, min_length=8, description="User password (minimum 8 characters)"
    )
    role: Optional[str] = Field(None, pattern="^(admin|user)$", description="User role")


class AdminPasswordChange(BaseModel):
    new_password: str = Field(
        ..., min_length=8, description="New password (minimum 8 characters)"
    )


class UserResponse(UserBase):
    id: UUID
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None

    class Config:
        from_attributes = True
