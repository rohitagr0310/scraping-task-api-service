from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
from uuid import UUID


# Base schemas for ProductDescriptions
class ProductDescriptionBase(BaseModel):
    tool_used: str
    run_id: Optional[UUID] = None
    name: Optional[str] = None
    price: Optional[float] = None
    discount_percent: Optional[int] = None
    rating: Optional[float] = None
    rating_count: Optional[int] = None
    review_count: Optional[int] = None
    image_url: Optional[str] = None
    highlights: Optional[Dict[str, Any]] = None
    description: Optional[str] = None
    is_preferred: bool = False
    scraped_at: datetime


class ProductDescriptionCreate(BaseModel):
    tool_used: str
    run_id: Optional[UUID] = None
    name: Optional[str] = None
    price: Optional[float] = None
    discount_percent: Optional[int] = None
    rating: Optional[float] = None
    rating_count: Optional[int] = None
    review_count: Optional[int] = None
    image_url: Optional[str] = None
    highlights: Optional[Dict[str, Any]] = None
    description: Optional[str] = None


class ProductDescriptionUpdate(BaseModel):
    name: Optional[str] = None
    price: Optional[float] = None
    discount_percent: Optional[int] = None
    rating: Optional[float] = None
    rating_count: Optional[int] = None
    review_count: Optional[int] = None
    image_url: Optional[str] = None
    highlights: Optional[Dict[str, Any]] = None
    description: Optional[str] = None
    is_preferred: Optional[bool] = None


class ProductDescriptionResponse(ProductDescriptionBase):
    id: UUID
    product_id: UUID
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# Base schemas for Products
class ProductBase(BaseModel):
    url: str


class ProductCreate(BaseModel):
    url: str
    tool_used: str
    name: Optional[str] = None
    price: Optional[float] = None
    discount_percent: Optional[int] = None
    rating: Optional[float] = None
    rating_count: Optional[int] = None
    review_count: Optional[int] = None
    image_url: Optional[str] = None
    highlights: Optional[Dict[str, Any]] = None
    description: Optional[str] = None


class ProductUpdate(BaseModel):
    url: Optional[str] = None


class ProductResponse(ProductBase):
    id: UUID
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# User view schemas (only preferred products)
class UserProductResponse(BaseModel):
    id: UUID
    url: str
    name: Optional[str] = None
    price: Optional[float] = None
    discount_percent: Optional[int] = None
    rating: Optional[float] = None
    rating_count: Optional[int] = None
    review_count: Optional[int] = None
    image_url: Optional[str] = None
    highlights: Optional[Dict[str, Any]] = None
    description: Optional[str] = None
    tool_used: str
    scraped_at: datetime
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Admin view schemas (all products with tool-specific data)
class AdminProductResponse(BaseModel):
    id: UUID
    url: str
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None
    product_descriptions: List[ProductDescriptionResponse] = []

    class Config:
        from_attributes = True


# Preference management
class SetPreferenceRequest(BaseModel):
    product_id: UUID
    tool_used: str
