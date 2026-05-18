from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func, select, update, and_, delete
from sqlalchemy.orm import selectinload
from app.models.products import Products
from app.models.product_descriptions import ProductDescriptions
from app.models.product_embeddings import ProductEmbeddings
from app.schemas.product_schemas import (
    ProductCreate,
    ProductResponse,
    ProductDescriptionUpdate,
    ProductDescriptionResponse,
    UserProductResponse,
    AdminProductResponse,
    SetPreferenceRequest,
)
from fastapi import HTTPException
from typing import Dict, Any, Optional
from uuid import UUID


class ProductService:
    def __init__(self, db: AsyncSession):
        self.db: AsyncSession = db

    # User APIs - Read-only, preferred products only
    async def get_user_products(
        self, page_number: int = 1, page_size: int = 100
    ) -> Dict[str, Any]:
        skip = (page_number - 1) * page_size
        limit = page_size

        # Get total count separately - count products with preferred descriptions
        total_result = await self.db.execute(
            select(func.count(func.distinct(Products.id)))
            .select_from(Products)
            .join(
                ProductDescriptions,
                and_(
                    Products.id == ProductDescriptions.product_id,
                    ProductDescriptions.is_preferred,
                    ProductDescriptions.deleted_at.is_(None),
                ),
            )
            .where(Products.deleted_at.is_(None))
        )
        total = total_result.scalar()
        page_metadata: Dict[str, int] = {
            "page_number": page_number,
            "total_pages": 0,
            "size": limit,
            "total": total,
        }
        page_metadata["total_pages"] = (total + limit - 1) // limit

        if page_number > page_metadata["total_pages"] and total > 0:
            from fastapi import HTTPException

            raise HTTPException(status_code=404, detail="Page not found")

        # Get products with their preferred descriptions
        result = await self.db.execute(
            select(Products, ProductDescriptions)
            .join(
                ProductDescriptions,
                and_(
                    Products.id == ProductDescriptions.product_id,
                    ProductDescriptions.is_preferred,
                    ProductDescriptions.deleted_at.is_(None),
                ),
            )
            .where(Products.deleted_at.is_(None))
            .offset(skip)
            .limit(limit)
        )
        products = result.all()

        user_products = []
        for product, desc in products:
            user_products.append(
                UserProductResponse(
                    id=product.id,
                    url=product.url,
                    name=desc.name,
                    price=desc.price,
                    discount_percent=desc.discount_percent,
                    rating=desc.rating,
                    rating_count=desc.rating_count,
                    review_count=desc.review_count,
                    image_url=desc.image_url,
                    highlights=desc.highlights,
                    description=desc.description,
                    tool_used=desc.tool_used,
                    scraped_at=desc.scraped_at,
                    created_at=product.created_at,
                    updated_at=product.updated_at,
                )
            )

        return {
            "data": user_products,
            "metadata": page_metadata,
        }

    async def get_user_product_by_id(self, product_id: UUID) -> UserProductResponse:
        result = await self.db.execute(
            select(Products, ProductDescriptions)
            .join(
                ProductDescriptions,
                and_(
                    Products.id == ProductDescriptions.product_id,
                    ProductDescriptions.is_preferred,
                    ProductDescriptions.deleted_at.is_(None),
                ),
            )
            .where(and_(Products.id == product_id, Products.deleted_at.is_(None)))
        )
        product_data = result.first()
        if not product_data:
            raise HTTPException(
                status_code=404,
                detail="Product not found or no preferred version available",
            )

        product, desc = product_data
        return UserProductResponse(
            id=product.id,
            url=product.url,
            name=desc.name,
            price=desc.price,
            discount_percent=desc.discount_percent,
            rating=desc.rating,
            rating_count=desc.rating_count,
            review_count=desc.review_count,
            image_url=desc.image_url,
            highlights=desc.highlights,
            description=desc.description,
            tool_used=desc.tool_used,
            scraped_at=desc.scraped_at,
            created_at=product.created_at,
            updated_at=product.updated_at,
        )

    # Admin APIs - Full CRUD
    async def get_admin_products(
        self, page_number: int = 1, page_size: int = 100
    ) -> Dict[str, Any]:
        skip = (page_number - 1) * page_size
        limit = page_size

        # Get total count separately
        total_result = await self.db.execute(
            select(func.count())
            .select_from(Products)
            .where(Products.deleted_at.is_(None))
        )
        total = total_result.scalar()
        page_metadata: Dict[str, int] = {
            "page_number": page_number,
            "total_pages": 0,
            "size": limit,
            "total": total,
        }
        page_metadata["total_pages"] = (total + limit - 1) // limit

        if page_number > page_metadata["total_pages"] and total > 0:
            from fastapi import HTTPException

            raise HTTPException(status_code=404, detail="Page not found")

        result = await self.db.execute(
            select(Products)
            .options(selectinload(Products.product_descriptions))
            .where(Products.deleted_at.is_(None))
            .offset(skip)
            .limit(limit)
        )
        products = result.scalars().all()

        admin_products = []
        for product in products:
            # Filter out deleted descriptions
            active_descriptions = [
                desc for desc in product.product_descriptions if desc.deleted_at is None
            ]
            admin_products.append(
                AdminProductResponse(
                    id=product.id,
                    url=product.url,
                    created_at=product.created_at,
                    updated_at=product.updated_at,
                    deleted_at=product.deleted_at,
                    product_descriptions=[
                        ProductDescriptionResponse.from_orm(desc)
                        for desc in active_descriptions
                    ],
                )
            )

        return {
            "data": admin_products,
            "metadata": page_metadata,
        }

    async def get_admin_product_by_id(self, product_id: UUID) -> AdminProductResponse:
        result = await self.db.execute(
            select(Products)
            .options(selectinload(Products.product_descriptions))
            .where(and_(Products.id == product_id, Products.deleted_at.is_(None)))
        )
        product = result.scalar_one_or_none()
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")

        # Filter out deleted descriptions
        active_descriptions = [
            desc for desc in product.product_descriptions if desc.deleted_at is None
        ]
        return AdminProductResponse(
            id=product.id,
            url=product.url,
            created_at=product.created_at,
            updated_at=product.updated_at,
            deleted_at=product.deleted_at,
            product_descriptions=[
                ProductDescriptionResponse.from_orm(desc)
                for desc in active_descriptions
            ],
        )

    async def create_product(self, product_data: ProductCreate) -> ProductResponse:
        # Check if URL already exists
        result = await self.db.execute(
            select(Products).where(
                Products.url == product_data.url, Products.deleted_at.is_(None)
            )
        )
        existing = result.scalar_one_or_none()
        if existing:
            raise HTTPException(
                status_code=400, detail="Product with this URL already exists"
            )

        # Check if tool-specific data already exists for this URL
        result = await self.db.execute(
            select(ProductDescriptions).where(
                and_(
                    ProductDescriptions.tool_used == product_data.tool_used,
                    ProductDescriptions.product_id.in_(
                        select(Products.id).where(Products.url == product_data.url)
                    ),
                )
            )
        )
        existing_desc = result.scalar_one_or_none()
        if existing_desc:
            raise HTTPException(
                status_code=400,
                detail="Product description for this tool already exists",
            )

        # Create the product
        # 1. Check for existing product
        result = await self.db.execute(
            select(Products).where(Products.url == product_data.url)
        )
        product = result.scalar_one_or_none()

        is_new_product = product is None

        if is_new_product:
            product = Products(url=product_data.url)
            self.db.add(product)
            # Flush to populate product.id for the description foreign key
            await self.db.flush()

        new_description = ProductDescriptions(
            product_id=product.id,
            tool_used=product_data.tool_used,
            run_id=None,
            name=product_data.name,
            price=product_data.price,
            discount_percent=product_data.discount_percent,
            rating=product_data.rating,
            rating_count=product_data.rating_count,
            review_count=product_data.review_count,
            image_url=product_data.image_url,
            highlights=product_data.highlights,
            description=product_data.description,
            is_preferred=is_new_product,  # True if new, False if existed
        )

        self.db.add(new_description)

        await self.db.commit()
        await self.db.refresh(product)
        return ProductResponse.from_orm(product)

    async def update_product_description(
        self, product_id: UUID, tool_used: str, update_data: ProductDescriptionUpdate
    ) -> ProductDescriptionResponse:
        # Find the specific product description
        result = await self.db.execute(
            select(ProductDescriptions).where(
                and_(
                    ProductDescriptions.product_id == product_id,
                    ProductDescriptions.tool_used == tool_used,
                    ProductDescriptions.deleted_at.is_(None),
                )
            )
        )
        desc = result.scalar_one_or_none()
        if not desc:
            raise HTTPException(status_code=404, detail="Product description not found")

        update_Dict = update_data.Dict(exclude_unset=True)
        if update_Dict:
            await self.db.execute(
                update(ProductDescriptions)
                .where(
                    and_(
                        ProductDescriptions.product_id == product_id,
                        ProductDescriptions.tool_used == tool_used,
                    )
                )
                .values(**update_Dict)
            )
            await self.db.commit()
            await self.db.refresh(desc)
        return ProductDescriptionResponse.from_orm(desc)

    async def delete_product_description(
        self, product_id: UUID, tool_used: str
    ) -> Dict:
        # Find the specific product description
        result = await self.db.execute(
            select(ProductDescriptions).where(
                and_(
                    ProductDescriptions.product_id == product_id,
                    ProductDescriptions.tool_used == tool_used,
                    ProductDescriptions.deleted_at.is_(None),
                )
            )
        )
        desc = result.scalar_one_or_none()
        if not desc:
            raise HTTPException(status_code=404, detail="Product description not found")

        # Soft delete the description
        await self.db.execute(
            update(ProductDescriptions)
            .where(
                and_(
                    ProductDescriptions.product_id == product_id,
                    ProductDescriptions.tool_used == tool_used,
                )
            )
            .values(deleted_at=func.now())
        )
        # Hard delete all embeddings for this description
        await self.db.execute(
            delete(ProductEmbeddings).where(
                ProductEmbeddings.product_description_id == desc.id
            )
        )
        await self.db.commit()
        return {"message": "Product description deleted successfully"}

    async def set_preferred_tool(
        self, preference_data: SetPreferenceRequest, changed_by: Optional[UUID] = None
    ) -> Dict:
        # First, get the current preferred tool for logging
        old_preferred_result = await self.db.execute(
            select(ProductDescriptions.tool_used).where(
                and_(
                    ProductDescriptions.product_id == preference_data.product_id,
                    ProductDescriptions.is_preferred,
                )
            )
        )
        old_tool = old_preferred_result.scalar_one_or_none()

        # Unset all preferences for this product
        await self.db.execute(
            update(ProductDescriptions)
            .where(ProductDescriptions.product_id == preference_data.product_id)
            .values(is_preferred=False)
        )

        # Hard delete embedding for this product since preference is changing
        await self.db.execute(
            delete(ProductEmbeddings).where(
                ProductEmbeddings.product_description_id.in_(
                    select(ProductDescriptions.id).where(
                        ProductDescriptions.product_id == preference_data.product_id
                    )
                )
            )
        )

        # Set the new preferred tool and reset embedding status to trigger re-embedding
        result = await self.db.execute(
            update(ProductDescriptions)
            .where(
                and_(
                    ProductDescriptions.product_id == preference_data.product_id,
                    ProductDescriptions.tool_used == preference_data.tool_used,
                )
            )
            .values(
                is_preferred=True, embedding_status="pending", last_embedded_at=None
            )
            .returning(ProductDescriptions)
        )
        updated_desc = result.scalar_one_or_none()
        if not updated_desc:
            raise HTTPException(status_code=404, detail="Product description not found")

        # Log the change
        from app.models.change_preference_log import ChangePreferenceLog

        log_entry = ChangePreferenceLog(
            product_id=preference_data.product_id,
            old_preferred_tool=old_tool,
            new_preferred_tool=preference_data.tool_used,
            changed_by=changed_by,
        )
        self.db.add(log_entry)

        await self.db.commit()
        return {"message": "Preferred tool set successfully"}

    async def delete_product(self, product_id: UUID) -> Dict:
        # Soft delete the product and all associated descriptions
        await self.db.execute(
            update(Products)
            .where(Products.id == product_id)
            .values(deleted_at=func.now())
        )
        await self.db.execute(
            update(ProductDescriptions)
            .where(ProductDescriptions.product_id == product_id)
            .values(deleted_at=func.now())
        )
        # Hard delete all embeddings for the product's descriptions
        await self.db.execute(
            delete(ProductEmbeddings).where(
                ProductEmbeddings.product_description_id.in_(
                    select(ProductDescriptions.id).where(
                        ProductDescriptions.product_id == product_id
                    )
                )
            )
        )
        await self.db.commit()
        return {
            "message": "Product and all associated descriptions deleted successfully"
        }
