from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.scraper_runs_metadata import ScraperRunsMetadata
from app.schemas.scraper_runs_metadata_schemas import ScraperRunsMetadataResponse
from typing import List


class ScraperRunsMetadataService:
    def __init__(self, db: AsyncSession):
        self.db: AsyncSession = db

    async def get_scraper_runs(
        self, skip: int = 0, limit: int = 100
    ) -> List[ScraperRunsMetadataResponse]:
        result = await self.db.execute(
            select(ScraperRunsMetadata)
            .where(ScraperRunsMetadata.deleted_at.is_(None))
            .offset(skip)
            .limit(limit)
        )
        runs = result.scalars().all()
        return [ScraperRunsMetadataResponse.from_orm(run) for run in runs]
