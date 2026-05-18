"""
User model.
"""

from typing import Any
from sqlalchemy import Text, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm.properties import MappedColumn
from app.database.database import Base
from app.models.enums import user_role_enum
from datetime import datetime
import uuid
from sqlalchemy.orm import mapped_column, relationship


class User(Base):
    __tablename__ = "users"

    id: MappedColumn[Any] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    username: MappedColumn[Any] = mapped_column(Text, unique=True, nullable=False)
    password_hash: MappedColumn[Any] = mapped_column(Text, nullable=False)
    role: MappedColumn[Any] = mapped_column(
        user_role_enum, nullable=False, default="user"
    )
    created_at: MappedColumn[Any] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow
    )
    updated_at: MappedColumn[Any] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    deleted_at: MappedColumn[Any] = mapped_column(DateTime, nullable=True)

    # Relationship to blacklisted tokens
    blacklisted_tokens: MappedColumn[Any] = relationship(
        "BlacklistedToken", back_populates="user", cascade="all, delete-orphan"
    )
