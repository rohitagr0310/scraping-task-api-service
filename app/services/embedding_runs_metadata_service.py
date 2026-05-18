from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.embedding_runs_metadata import EmbeddingRunsMetadata
from app.schemas.embedding_runs_metadata_schemas import EmbeddingRunsMetadataResponse
from typing import Dict, Any


class EmbeddingRunsMetadataService:
    def __init__(self, db: AsyncSession):
        self.db: AsyncSession = db

    async def get_embedding_run_metadata(
        self, run_id: str
    ) -> EmbeddingRunsMetadataResponse:
        result = await self.db.execute(
            select(EmbeddingRunsMetadata).where(
                EmbeddingRunsMetadata.id == run_id,
                EmbeddingRunsMetadata.deleted_at.is_(None),
            )
        )
        run_metadata = result.scalar_one_or_none()
        if not run_metadata:
            from fastapi import HTTPException

            raise HTTPException(
                status_code=404, detail="Embedding run metadata not found"
            )
        return EmbeddingRunsMetadataResponse.from_orm(run_metadata)

    async def get_embedding_runs(
        self, page_number: int = 1, page_size: int = 100
    ) -> Dict[str, Any]:
        skip = (page_number - 1) * page_size
        limit = page_size

        from sqlalchemy import func

        total_result = await self.db.execute(
            select(func.count())
            .select_from(EmbeddingRunsMetadata)
            .where(EmbeddingRunsMetadata.deleted_at.is_(None))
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
            select(EmbeddingRunsMetadata)
            .where(EmbeddingRunsMetadata.deleted_at.is_(None))
            .offset(skip)
            .limit(limit)
        )
        runs = result.scalars().all()
        data = [EmbeddingRunsMetadataResponse.from_orm(run) for run in runs]

        return {"data": data, "metadata": page_metadata}
