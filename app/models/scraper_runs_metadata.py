"""
ScraperRunsMetadata model.
"""

from sqlalchemy import Integer, DateTime, Numeric, Uuid
from app.database.database import Base
from app.models.enums import run_type_enum, scraping_tool_enum
from datetime import datetime
import uuid
from sqlalchemy.orm import mapped_column
from typing import Any
from sqlalchemy.orm.properties import MappedColumn


class ScraperRunsMetadata(Base):
    __tablename__ = "scraper_runs_metadata"

    id: MappedColumn[Uuid] = mapped_column(
        Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    tool_used: MappedColumn[Any] = mapped_column(scraping_tool_enum, nullable=False)
    run_type: MappedColumn[Any] = mapped_column(run_type_enum, nullable=False)
    started_at: MappedColumn[Any] = mapped_column(DateTime, nullable=False)
    completed_at: MappedColumn[Any] = mapped_column(DateTime, nullable=True)
    total_attempted: MappedColumn[Any] = mapped_column(
        Integer, nullable=False, default=0
    )
    total_succeeded: MappedColumn[Any] = mapped_column(
        Integer, nullable=False, default=0
    )
    total_failed: MappedColumn[Any] = mapped_column(Integer, nullable=False, default=0)
    execution_time_seconds: MappedColumn[Any] = mapped_column(Numeric, nullable=True)
    items_per_minute: MappedColumn[Any] = mapped_column(Numeric, nullable=True)
    created_at: MappedColumn[Any] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow
    )
    updated_at: MappedColumn[Any] = mapped_column(
        DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    deleted_at: MappedColumn[Any] = mapped_column(DateTime, nullable=True)
