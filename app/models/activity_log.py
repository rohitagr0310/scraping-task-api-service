"""
ActivityLog model.
"""

from typing import Optional
from sqlalchemy import Integer, Text, Boolean, DateTime, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship, Mapped, mapped_column
from app.database.database import Base
from datetime import datetime
import uuid

from app.models.enums import scraping_tool_enum, activity_type_enum


class ActivityLog(Base):
    __tablename__ = "activity_log"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    tool_used: Mapped[str] = mapped_column(scraping_tool_enum, nullable=False)
    activity_type: Mapped[str] = mapped_column(activity_type_enum, nullable=False)
    product: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    product_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    retry_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    human_review_flag: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False
    )
    run_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("scraper_runs_metadata.id"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    # Relationship - Many-to-One
    run = relationship("ScraperRunsMetadata")


# Indexes
Index(
    "idx_activity_log_retry",
    ActivityLog.product_url,
    ActivityLog.tool_used,
    ActivityLog.retry_count,
    ActivityLog.human_review_flag,
)
