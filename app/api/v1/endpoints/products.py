from typing import Dict, Any
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.database.database import get_db_session
from app.services.product_service import ProductService
from app.schemas.product_schemas import (
    ProductCreate,
    ProductResponse,
    ProductDescriptionUpdate,
    UserProductResponse,
    AdminProductResponse,
    SetPreferenceRequest,
)
from app.schemas.base_schemas import BaseResponse
from app.core.responses import COMMON_RESPONSES, ADMIN_RESPONSES, ADMIN_CRUD_RESPONSES
from uuid import UUID
from app.utils.auth import get_current_user, get_current_admin_user
from app.schemas.user_schemas import UserResponse
from app.models.user import User

router = APIRouter()


# User APIs - Read-only, preferred products only
@router.get(
    path="/",
    response_model=BaseResponse,
    summary="Get Preferred Products",
    description="Retrieve a list of preferred products - User access",
    responses=COMMON_RESPONSES,
)
async def read_user_products(
    page_number: int = Query(1, ge=1, description="Page number for pagination"),
    page_size: int = Query(
        100, ge=1, le=100, description="Number of products per page"
    ),
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
) -> BaseResponse:
    """Get all preferred products - User access"""
    service = ProductService(db)
    products: Dict[str, Any] = await service.get_user_products(
        page_number=page_number, page_size=page_size
    )
    return BaseResponse(
        message="Products retrieved successfully",
        data=[product.model_dump() for product in products["data"]],
        metadata=products["metadata"],
    )


@router.get(
    path="/{product_id}",
    response_model=BaseResponse,
    summary="Get Preferred Product by ID",
    description="Retrieve a preferred product by ID - User access",
    responses={
        **COMMON_RESPONSES,
        404: {"model": BaseResponse, "description": "Product not found"},
    },
)
async def read_user_product(
    product_id: UUID,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
) -> BaseResponse:
    """Get a specific preferred product - User access"""
    service = ProductService(db)
    product: UserProductResponse = await service.get_user_product_by_id(product_id)
    return BaseResponse(
        message="Product retrieved successfully", data=product.model_dump()
    )


# Admin APIs - Full CRUD
admin_router = APIRouter()


@admin_router.get(
    path="/",
    response_model=BaseResponse,
    summary="Get All Products",
    description="Retrieve a list of all products with tool-specific data - Admin only",
    responses=ADMIN_RESPONSES,
)
async def read_admin_products(
    page_number: int = Query(1, ge=1, description="Page number for pagination"),
    page_size: int = Query(
        100, ge=1, le=100, description="Number of products per page"
    ),
    db: AsyncSession = Depends(get_db_session),
    current_user: UserResponse = Depends(get_current_admin_user),
) -> BaseResponse:
    """Get all products with full data - Admin only"""
    service = ProductService(db)
    products: Dict[str, Any] = await service.get_admin_products(
        page_number=page_number, page_size=page_size
    )
    return BaseResponse(
        message="Products retrieved successfully",
        data=[product.model_dump() for product in products["data"]],
        metadata=products["metadata"],
    )


@admin_router.get(
    path="/{product_id}",
    response_model=BaseResponse,
    summary="Get Product by ID",
    description="Retrieve a product by ID with all tool-specific data - Admin only",
    responses=ADMIN_CRUD_RESPONSES,
)
async def read_admin_product(
    product_id: UUID,
    db: AsyncSession = Depends(get_db_session),
    current_user: UserResponse = Depends(get_current_admin_user),
) -> BaseResponse:
    """Get a specific product with full data - Admin only"""
    service = ProductService(db)
    product: AdminProductResponse = await service.get_admin_product_by_id(product_id)
    return BaseResponse(
        message="Product retrieved successfully", data=product.model_dump()
    )


@admin_router.post(
    path="/",
    response_model=BaseResponse,
    summary="Create Product",
    description="Create a new product - Admin only",
    responses=ADMIN_CRUD_RESPONSES,
)
async def create_product(
    product_data: ProductCreate,
    db: AsyncSession = Depends(get_db_session),
    current_user: UserResponse = Depends(get_current_admin_user),
) -> BaseResponse:
    """Create a new product - Admin only"""
    service = ProductService(db)
    product: ProductResponse = await service.create_product(product_data)
    return BaseResponse(
        message="Product created successfully", data=product.model_dump()
    )


@admin_router.put(
    path="/{product_id}/{tool_used}",
    response_model=BaseResponse,
    summary="Update Product Description",
    description="Update product data for a specific tool - Admin only",
    responses=ADMIN_CRUD_RESPONSES,
)
async def update_product_description(
    product_id: UUID,
    tool_used: str,
    update_data: ProductDescriptionUpdate,
    db: AsyncSession = Depends(get_db_session),
    current_user: UserResponse = Depends(get_current_admin_user),
) -> BaseResponse:
    """Update product data for a specific tool - Admin only"""
    service = ProductService(db)
    desc = await service.update_product_description(product_id, tool_used, update_data)
    return BaseResponse(
        message="Product description updated successfully", data=desc.model_dump()
    )


@admin_router.delete(
    path="/{product_id}/{tool_used}",
    response_model=BaseResponse,
    summary="Delete Product Description",
    description="Delete product tool data - Admin only",
    responses=ADMIN_CRUD_RESPONSES,
)
async def delete_product_description(
    product_id: UUID,
    tool_used: str,
    db: AsyncSession = Depends(get_db_session),
    current_user: UserResponse = Depends(get_current_admin_user),
) -> BaseResponse:
    """Delete product tool data - Admin only"""
    service = ProductService(db)
    result = await service.delete_product_description(product_id, tool_used)
    return BaseResponse(message=result["message"])


@admin_router.post(
    path="/change-preference",
    response_model=BaseResponse,
    summary="Set Preferred Tool",
    description="Set preferred tool for a product - Admin only",
    responses=ADMIN_CRUD_RESPONSES,
)
async def set_preferred_tool(
    preference_data: SetPreferenceRequest,
    db: AsyncSession = Depends(get_db_session),
    current_user: UserResponse = Depends(get_current_admin_user),
) -> BaseResponse:
    """Set preferred tool for a product - Admin only"""
    service = ProductService(db)
    result = await service.set_preferred_tool(preference_data, current_user.id)
    return BaseResponse(message=result["message"])


@admin_router.delete(
    path="/{product_id}",
    response_model=BaseResponse,
    summary="Delete Product",
    description="Delete a product and all associated tool data - Admin only",
    responses=ADMIN_CRUD_RESPONSES,
)
async def delete_product(
    product_id: UUID,
    db: AsyncSession = Depends(get_db_session),
    current_user: UserResponse = Depends(get_current_admin_user),
) -> BaseResponse:
    """Delete a product and all associated tool data - Admin only"""
    service = ProductService(db)
    result = await service.delete_product(product_id)
    return BaseResponse(message=result["message"])
