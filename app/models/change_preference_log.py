"""
ChangePreferenceLog model.
"""

from typing import Any
from sqlalchemy import Text, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.orm.properties import MappedColumn
from sqlalchemy.orm.relationships import _RelationshipDeclared
from app.database.database import Base
from sqlalchemy.orm import mapped_column

from datetime import datetime
import uuid

from app.models.enums import scraping_tool_enum


class ChangePreferenceLog(Base):
    __tablename__ = "change_preference_log"

    id: MappedColumn[Any] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    product_id: MappedColumn[Any] = mapped_column(
        UUID(as_uuid=True), ForeignKey("products.id"), nullable=False
    )
    old_preferred_tool: MappedColumn[Any] = mapped_column(
        scraping_tool_enum, nullable=True
    )
    new_preferred_tool: MappedColumn[Any] = mapped_column(
        scraping_tool_enum, nullable=False
    )
    changed_by: MappedColumn[Any] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=True
    )
    changed_at: MappedColumn[Any] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow
    )
    created_at: MappedColumn[Any] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow
    )
    updated_at: MappedColumn[Any] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    deleted_at: MappedColumn[Any] = mapped_column(DateTime, nullable=True)

    # Relationship
    product: _RelationshipDeclared[Any] = relationship("Products")
    user: _RelationshipDeclared[Any] = relationship("User")
