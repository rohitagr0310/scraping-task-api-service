"""
ActivityLog model.
"""

from typing import Any
from sqlalchemy import Integer, Text, Boolean, DateTime, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm.properties import MappedColumn
from sqlalchemy.orm.relationships import _RelationshipDeclared
from sqlalchemy.orm import relationship
from app.database.database import Base
from datetime import datetime
import uuid
from sqlalchemy.orm import mapped_column

from app.models.enums import scraping_tool_enum, activity_type_enum


class ActivityLog(Base):
    __tablename__ = "activity_log"

    id: MappedColumn[Any] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    tool_used: MappedColumn[Any] = mapped_column(scraping_tool_enum, nullable=False)
    activity_type: MappedColumn[Any] = mapped_column(activity_type_enum, nullable=False)
    product: MappedColumn[Any] = mapped_column(JSONB, nullable=True)
    product_url: MappedColumn[Any] = mapped_column(Text, nullable=True)
    retry_count: MappedColumn[Any] = mapped_column(Integer, nullable=False, default=0)
    human_review_flag: MappedColumn[Any] = mapped_column(
        Boolean, nullable=False, default=False
    )
    run_id: MappedColumn[Any] = mapped_column(
        UUID(as_uuid=True), ForeignKey("scraper_runs_metadata.id"), nullable=True
    )
    created_at: MappedColumn[Any] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow
    )
    updated_at: MappedColumn[Any] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    deleted_at: MappedColumn[Any] = mapped_column(DateTime, nullable=True)
    # Relationship
    run: _RelationshipDeclared[Any] = relationship("ScraperRunsMetadata")


# Indexes
Index(
    "idx_activity_log_retry",
    ActivityLog.product_url,
    ActivityLog.tool_used,
    ActivityLog.retry_count,
    ActivityLog.human_review_flag,
)
