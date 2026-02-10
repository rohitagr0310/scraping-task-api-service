"""
Products model.
"""

from typing import Any
from sqlalchemy import DateTime, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.orm.properties import MappedColumn
from sqlalchemy.orm.relationships import _RelationshipDeclared
from app.database.database import Base
from sqlalchemy.orm import mapped_column
from datetime import datetime
import uuid


class Products(Base):
    __tablename__ = "products"

    id: MappedColumn[Any] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    url: MappedColumn[Any] = mapped_column(Text, unique=True, nullable=False)
    created_at: MappedColumn[Any] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow
    )
    updated_at: MappedColumn[Any] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    deleted_at: MappedColumn[Any] = mapped_column(DateTime, nullable=True)
    # Relationship
    descriptions: _RelationshipDeclared[Any] = relationship(
        "ProductDescriptions", back_populates="product"
    )
