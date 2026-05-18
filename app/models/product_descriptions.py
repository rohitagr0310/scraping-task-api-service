"""
ProductDescriptions model.
"""

from typing import Any, Optional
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
from sqlalchemy.orm import relationship, Mapped, mapped_column
from app.database.database import Base
from datetime import datetime
import uuid
from app.models.enums import scraping_tool_enum, embedding_status_enum
from app.models.scraper_runs_metadata import ScraperRunsMetadata


class ProductDescriptions(Base):
    __tablename__ = "product_descriptions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    product_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("products.id"), nullable=False
    )
    tool_used: Mapped[Any] = mapped_column(scraping_tool_enum, nullable=False)
    run_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("scraper_runs_metadata.id"), nullable=True
    )
    name: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    price: Mapped[Optional[float]] = mapped_column(Numeric, nullable=True)
    discount_percent: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    rating: Mapped[Optional[float]] = mapped_column(Numeric(2, 1), nullable=True)
    rating_count: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    review_count: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    image_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    highlights: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_preferred: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    embedding_status: Mapped[str] = mapped_column(
        embedding_status_enum, nullable=False, default="pending"
    )
    last_embedded_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    scraped_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    __table_args__ = (
        UniqueConstraint("product_id", "tool_used", name="unique_product_tool"),
    )

    # Relationships
    product = relationship("Products", back_populates="product_descriptions")
    run: Mapped[Optional["ScraperRunsMetadata"]] = relationship()
    embeddings = relationship(
        "ProductEmbeddings",
        back_populates="product_description",
        cascade="all, delete-orphan",
    )


# Indexes
Index(
    "idx_product_descriptions_preferred",
    ProductDescriptions.product_id,
    ProductDescriptions.is_preferred,
)
