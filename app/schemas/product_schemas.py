from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
from uuid import UUID


# Base schemas for ProductDescriptions
class ProductDescriptionBase(BaseModel):
    tool_used: str = Field(
        ..., min_length=1, max_length=100, description="Tool used for scraping"
    )
    run_id: Optional[UUID] = Field(None, description="Scraper run ID")
    name: Optional[str] = Field(
        None, min_length=1, max_length=500, description="Product name"
    )
    price: Optional[float] = Field(None, ge=0, description="Product price")
    discount_percent: Optional[int] = Field(
        None, ge=0, le=100, description="Discount percentage"
    )
    rating: Optional[float] = Field(None, ge=0, le=5, description="Product rating")
    rating_count: Optional[int] = Field(None, ge=0, description="Number of ratings")
    review_count: Optional[int] = Field(None, ge=0, description="Number of reviews")
    image_url: Optional[str] = Field(None, description="Product image URL")
    highlights: Optional[Dict[str, Any]] = Field(None, description="Product highlights")
    description: Optional[str] = Field(None, description="Product description")
    is_preferred: bool = Field(
        False, description="Whether this is the preferred product"
    )
    scraped_at: datetime = Field(..., description="When the product was scraped")


class ProductDescriptionCreate(BaseModel):
    tool_used: str = Field(
        ..., min_length=1, max_length=100, description="Tool used for scraping"
    )
    run_id: Optional[UUID] = Field(None, description="Scraper run ID")
    name: Optional[str] = Field(
        None, min_length=1, max_length=500, description="Product name"
    )
    price: Optional[float] = Field(None, ge=0, description="Product price")
    discount_percent: Optional[int] = Field(
        None, ge=0, le=100, description="Discount percentage"
    )
    rating: Optional[float] = Field(None, ge=0, le=5, description="Product rating")
    rating_count: Optional[int] = Field(None, ge=0, description="Number of ratings")
    review_count: Optional[int] = Field(None, ge=0, description="Number of reviews")
    image_url: Optional[str] = Field(None, description="Product image URL")
    highlights: Optional[Dict[str, Any]] = Field(None, description="Product highlights")
    description: Optional[str] = Field(None, description="Product description")


class ProductDescriptionUpdate(BaseModel):
    name: Optional[str] = Field(
        None, min_length=1, max_length=500, description="Product name"
    )
    price: Optional[float] = Field(None, ge=0, description="Product price")
    discount_percent: Optional[int] = Field(
        None, ge=0, le=100, description="Discount percentage"
    )
    rating: Optional[float] = Field(None, ge=0, le=5, description="Product rating")
    rating_count: Optional[int] = Field(None, ge=0, description="Number of ratings")
    review_count: Optional[int] = Field(None, ge=0, description="Number of reviews")
    image_url: Optional[str] = Field(None, description="Product image URL")
    highlights: Optional[Dict[str, Any]] = Field(None, description="Product highlights")
    description: Optional[str] = Field(None, description="Product description")
    is_preferred: Optional[bool] = Field(
        None, description="Whether this is the preferred product"
    )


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
    url: str = Field(..., description="Product URL")


class ProductCreate(BaseModel):
    url: str = Field(..., description="Product URL")
    tool_used: str = Field(
        "MANUAL", min_length=1, max_length=100, description="Tool used for scraping"
    )
    name: Optional[str] = Field(
        None, min_length=1, max_length=500, description="Product name"
    )
    price: Optional[float] = Field(None, ge=0, description="Product price")
    discount_percent: Optional[int] = Field(
        None, ge=0, le=100, description="Discount percentage"
    )
    rating: Optional[float] = Field(None, ge=0, le=5, description="Product rating")
    rating_count: Optional[int] = Field(None, ge=0, description="Number of ratings")
    review_count: Optional[int] = Field(None, ge=0, description="Number of reviews")
    image_url: Optional[str] = Field(None, description="Product image URL")
    highlights: Optional[Dict[str, Any]] = Field(None, description="Product highlights")
    description: Optional[str] = Field(None, description="Product description")


class ProductUpdate(BaseModel):
    url: Optional[str] = Field(None, description="Product URL")


class ProductResponse(ProductBase):
    id: UUID
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# User view schemas (only preferred products)
class UserProductResponse(ProductDescriptionBase):
    id: UUID
    url: str = Field(..., description="Product URL")
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Admin view schemas (all products with tool-specific data)
class AdminProductResponse(BaseModel):
    id: UUID
    url: str = Field(..., description="Product URL")
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None
    product_descriptions: List[ProductDescriptionResponse] = Field(
        default_factory=list, description="Product descriptions from different tools"
    )

    class Config:
        from_attributes = True


# Preference management
class SetPreferenceRequest(BaseModel):
    product_id: UUID = Field(..., description="Product ID")
    tool_used: str = Field(
        ..., min_length=1, max_length=100, description="Tool used for scraping"
    )
