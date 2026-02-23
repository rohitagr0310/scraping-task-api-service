from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func, select, update
from app.models.activity_log import ActivityLog
from app.schemas.activity_log_schemas import ActivityLogUpdate, ActivityLogResponse
from fastapi import HTTPException
from typing import List, Dict, Any
from uuid import UUID


class ActivityLogService:
    def __init__(self, db: AsyncSession):
        self.db: AsyncSession = db

    async def get_activity_log_by_id(
        self, activity_log_id: UUID
    ) -> ActivityLogResponse:
        result = await self.db.execute(
            select(ActivityLog).where(
                ActivityLog.id == activity_log_id, ActivityLog.deleted_at.is_(None)
            )
        )
        activity_log = result.scalar_one_or_none()
        if not activity_log:
            raise HTTPException(status_code=404, detail="Activity log not found")
        return ActivityLogResponse.from_orm(activity_log)

    async def get_activity_logs(
        self, page_number: int = 1, page_size: int = 100
    ) -> Dict[str, Any]:
        skip = (page_number - 1) * page_size
        limit = page_size

        # Get total count separately
        total_result = await self.db.execute(
            select(func.count())
            .select_from(ActivityLog)
            .where(ActivityLog.deleted_at.is_(None))
        )
        page_metadata: Dict[str, int] = {
            "page_number": page_number,
            "total_pages": 0,
            "size": limit,
            "total": 0,
        }
        page_metadata["total"] = total_result.scalar()
        page_metadata["total_pages"] = (page_metadata["total"] + limit - 1) // limit
        total_pages = (page_metadata["total"] + limit - 1) // limit

        if page_number > total_pages:
            raise HTTPException(status_code=404, detail="Page not found")

        result = await self.db.execute(
            select(ActivityLog)
            .where(ActivityLog.deleted_at.is_(None))
            .offset(skip)
            .limit(limit)
        )
        activity_logs = result.scalars().all()
        data: List[ActivityLogResponse] = [
            ActivityLogResponse.from_orm(log) for log in activity_logs
        ]

        return {
            "data": data,
            "metadata": page_metadata,
        }

    async def update_activity_log(
        self, activity_log_id: UUID, update_data: ActivityLogUpdate
    ) -> ActivityLogResponse:
        # Verify activity log exists
        result = await self.db.execute(
            select(ActivityLog).where(
                ActivityLog.id == activity_log_id, ActivityLog.deleted_at.is_(None)
            )
        )
        activity_log = result.scalar_one_or_none()
        if not activity_log:
            raise HTTPException(status_code=404, detail="Activity log not found")

        update_Dict = update_data.model_dump(exclude_unset=True)
        if update_Dict:
            await self.db.execute(
                update(ActivityLog)
                .where(ActivityLog.id == activity_log_id)
                .values(**update_Dict)
            )
            await self.db.commit()
            await self.db.refresh(activity_log)
        return ActivityLogResponse.from_orm(activity_log)
