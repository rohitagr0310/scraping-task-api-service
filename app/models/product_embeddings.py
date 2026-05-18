"""
ProductEmbeddings model for storing vector embeddings of product descriptions.
"""

from typing import Optional
from sqlalchemy import DateTime, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship, Mapped, mapped_column
from pgvector.sqlalchemy import Vector
from app.database.database import Base
from datetime import datetime
import uuid


class ProductEmbeddings(Base):
    __tablename__ = "product_embeddings"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    product_description_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("product_descriptions.id"),
        nullable=False,
        index=True,
    )
    embedding_model_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("embedding_models.id"),
        nullable=False,
        index=True,
    )
    embedding_vector: Mapped[Optional[list]] = mapped_column(
        Vector(768), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    # Relationships
    product_description = relationship(
        "ProductDescriptions", back_populates="embeddings"
    )
    embedding_model = relationship(
        "EmbeddingModels", back_populates="product_embeddings"
    )


# Indexes
Index(
    "idx_product_embeddings_product_desc",
    ProductEmbeddings.product_description_id,
    ProductEmbeddings.embedding_model_id,
)
