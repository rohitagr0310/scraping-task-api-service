"""
ProductDescriptions model.
"""

from typing import Any
from sqlalchemy import (
    Integer,
    Text,
    Boolean,
    DateTime,
    Numeric,
    ForeignKey,
    UniqueConstraint,
    Index,
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.orm.properties import MappedColumn
from sqlalchemy.orm.relationships import _RelationshipDeclared
from app.database.database import Base
from sqlalchemy.orm import mapped_column
from datetime import datetime
import uuid

from app.models.enums import scraping_tool_enum


class ProductDescriptions(Base):
    __tablename__ = "product_descriptions"

    id: MappedColumn[Any] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    product_id: MappedColumn[Any] = mapped_column(
        UUID(as_uuid=True), ForeignKey("products.id"), nullable=False
    )
    tool_used: MappedColumn[Any] = mapped_column(scraping_tool_enum, nullable=False)
    run_id: MappedColumn[Any] = mapped_column(
        UUID(as_uuid=True), ForeignKey("scraper_runs_metadata.id"), nullable=True
    )
    name: MappedColumn[Any] = mapped_column(Text, nullable=True)
    price: MappedColumn[Any] = mapped_column(Numeric, nullable=True)
    discount_percent: MappedColumn[Any] = mapped_column(Integer, nullable=True)
    rating: MappedColumn[Any] = mapped_column(Numeric(2, 1), nullable=True)
    rating_count: MappedColumn[Any] = mapped_column(Integer, nullable=True)
    review_count: MappedColumn[Any] = mapped_column(Integer, nullable=True)
    image_url: MappedColumn[Any] = mapped_column(Text, nullable=True)
    highlights: MappedColumn[Any] = mapped_column(JSONB, nullable=True)
    description: MappedColumn[Any] = mapped_column(Text, nullable=True)
    is_preferred: MappedColumn[Any] = mapped_column(
        Boolean, nullable=False, default=False
    )
    scraped_at: MappedColumn[Any] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow
    )
    created_at: MappedColumn[Any] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow
    )
    updated_at: MappedColumn[Any] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    deleted_at: MappedColumn[Any] = mapped_column(DateTime, nullable=True)

    __table_args__ = (
        UniqueConstraint("product_id", "tool_used", name="unique_product_tool"),
    )

    # Relationship
    product: _RelationshipDeclared[Any] = relationship(
        "Products", back_populates="descriptions"
    )
    run: _RelationshipDeclared[Any] = relationship(argument="ScraperRunsMetadata")


# Indexes
Index(
    "idx_product_descriptions_preferred",
    ProductDescriptions.product_id,
    ProductDescriptions.is_preferred,
)
