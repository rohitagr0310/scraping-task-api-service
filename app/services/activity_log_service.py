from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from app.models.activity_log import ActivityLog
from app.schemas.activity_log_schemas import ActivityLogUpdate, ActivityLogResponse
from fastapi import HTTPException
from typing import List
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
        self, skip: int = 0, limit: int = 100
    ) -> List[ActivityLogResponse]:
        result = await self.db.execute(
            select(ActivityLog)
            .where(ActivityLog.deleted_at.is_(None))
            .offset(skip)
            .limit(limit)
        )
        activity_logs = result.scalars().all()
        return [ActivityLogResponse.from_orm(log) for log in activity_logs]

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

        update_dict = update_data.dict(exclude_unset=True)
        if update_dict:
            await self.db.execute(
                update(ActivityLog)
                .where(ActivityLog.id == activity_log_id)
                .values(**update_dict)
            )
            await self.db.commit()
            await self.db.refresh(activity_log)
        return ActivityLogResponse.from_orm(activity_log)
