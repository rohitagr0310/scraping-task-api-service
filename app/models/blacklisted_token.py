"""
BlacklistedToken model - stores revoked JWT token identifiers (JTIs).
"""

from typing import Any
from sqlalchemy import Text, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm.properties import MappedColumn
from app.database.database import Base
from datetime import datetime
import uuid
from sqlalchemy.orm import mapped_column, relationship


class BlacklistedToken(Base):
    __tablename__ = "blacklisted_tokens"

    id: MappedColumn[Any] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: MappedColumn[Any] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True
    )
    jti: MappedColumn[Any] = mapped_column(Text, nullable=False, index=True)
    blacklisted_at: MappedColumn[Any] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow
    )

    # relationships
    user = relationship("User", back_populates="blacklisted_tokens")
