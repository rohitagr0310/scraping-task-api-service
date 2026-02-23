from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.scraper_runs_metadata import ScraperRunsMetadata
from app.schemas.scraper_runs_metadata_schemas import ScraperRunsMetadataResponse
from typing import Dict, Any


class ScraperRunsMetadataService:
    def __init__(self, db: AsyncSession):
        self.db: AsyncSession = db

    async def get_scraper_run_metadata(
        self, run_id: str
    ) -> ScraperRunsMetadataResponse:
        result = await self.db.execute(
            select(ScraperRunsMetadata).where(
                ScraperRunsMetadata.id == run_id,
                ScraperRunsMetadata.deleted_at.is_(None),
            )
        )
        run_metadata = result.scalar_one_or_none()
        if not run_metadata:
            from fastapi import HTTPException

            raise HTTPException(
                status_code=404, detail="Scraper run metadata not found"
            )
        return ScraperRunsMetadataResponse.from_orm(run_metadata)

    async def get_scraper_runs(
        self, page_number: int = 1, page_size: int = 100
    ) -> Dict[str, Any]:
        skip = (page_number - 1) * page_size
        limit = page_size

        # Get total count separately
        from sqlalchemy import func

        total_result = await self.db.execute(
            select(func.count())
            .select_from(ScraperRunsMetadata)
            .where(ScraperRunsMetadata.deleted_at.is_(None))
        )
        total = total_result.scalar()
        page_metadata: Dict[str, int] = {
            "page_number": page_number,
            "total_pages": 0,
            "size": limit,
            "total": total,
        }
        page_metadata["total_pages"] = (total + limit - 1) // limit

        if page_number > page_metadata["total_pages"] and total > 0:
            from fastapi import HTTPException

            raise HTTPException(status_code=404, detail="Page not found")

        result = await self.db.execute(
            select(ScraperRunsMetadata)
            .where(ScraperRunsMetadata.deleted_at.is_(None))
            .offset(skip)
            .limit(limit)
        )
        runs = result.scalars().all()
        data = [ScraperRunsMetadataResponse.from_orm(run) for run in runs]

        return {
            "data": data,
            "metadata": page_metadata,
        }
