from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.models.change_preference_log import ChangePreferenceLog
from app.schemas.change_preference_log_schemas import ChangePreferenceLogResponse
from fastapi import HTTPException
from typing import List, Dict, Any
from uuid import UUID


class ChangePreferenceLogService:
    def __init__(self, db: AsyncSession):
        self.db: AsyncSession = db

    async def get_change_preference_log_by_id(
        self, log_id: UUID
    ) -> ChangePreferenceLogResponse:
        result = await self.db.execute(
            select(ChangePreferenceLog).where(
                ChangePreferenceLog.id == log_id,
                ChangePreferenceLog.deleted_at.is_(None),
            )
        )
        log = result.scalar_one_or_none()
        if not log:
            raise HTTPException(
                status_code=404, detail="Change preference log not found"
            )
        return ChangePreferenceLogResponse.from_orm(log)

    async def get_change_preference_logs(
        self, page_number: int = 1, page_size: int = 100
    ) -> Dict[str, Any]:
        skip = (page_number - 1) * page_size
        limit = page_size

        # Get total count separately
        total_result = await self.db.execute(
            select(func.count())
            .select_from(ChangePreferenceLog)
            .where(ChangePreferenceLog.deleted_at.is_(None))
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
            raise HTTPException(status_code=404, detail="Page not found")

        result = await self.db.execute(
            select(ChangePreferenceLog)
            .where(ChangePreferenceLog.deleted_at.is_(None))
            .offset(skip)
            .limit(limit)
        )
        logs = result.scalars().all()
        data = [ChangePreferenceLogResponse.from_orm(log) for log in logs]

        return {
            "data": data,
            "metadata": page_metadata,
        }

    async def get_change_preference_logs_for_product(
        self, product_id: UUID, skip: int = 0, limit: int = 100
    ) -> List[ChangePreferenceLogResponse]:
        result = await self.db.execute(
            select(ChangePreferenceLog)
            .where(
                ChangePreferenceLog.product_id == product_id,
                ChangePreferenceLog.deleted_at.is_(None),
            )
            .offset(skip)
            .limit(limit)
        )
        logs = result.scalars().all()
        return [ChangePreferenceLogResponse.from_orm(log) for log in logs]
