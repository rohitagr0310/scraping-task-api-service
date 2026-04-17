"""
ProductEmbeddings model for storing vector embeddings of product descriptions.
"""

from typing import Optional
from sqlalchemy import Integer, Text, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.database import Base
from datetime import datetime
import uuid


class EmbeddingModels(Base):
    __tablename__ = "embedding_models"

    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    embedding_model_name: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    embedding_dimensions: Mapped[int] = mapped_column(
        Integer, nullable=False, default=384
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    # Relationships
    product_embeddings = relationship(
        "ProductEmbeddings", back_populates="embedding_model"
    )
