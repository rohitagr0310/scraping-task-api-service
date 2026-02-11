from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from app.models.change_preference_log import ChangePreferenceLog
from app.schemas.change_preference_log_schemas import (
    ChangePreferenceLogUpdate,
    ChangePreferenceLogResponse,
)
from fastapi import HTTPException
from typing import List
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
        self, skip: int = 0, limit: int = 100
    ) -> List[ChangePreferenceLogResponse]:
        result = await self.db.execute(
            select(ChangePreferenceLog)
            .where(ChangePreferenceLog.deleted_at.is_(None))
            .offset(skip)
            .limit(limit)
        )
        logs = result.scalars().all()
        return [ChangePreferenceLogResponse.from_orm(log) for log in logs]

    async def update_change_preference_log(
        self, log_id: UUID, update_data: ChangePreferenceLogUpdate
    ) -> ChangePreferenceLogResponse:
        # Verify log exists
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

        update_dict = update_data.dict(exclude_unset=True)
        if update_dict:
            await self.db.execute(
                update(ChangePreferenceLog)
                .where(ChangePreferenceLog.id == log_id)
                .values(**update_dict)
            )
            await self.db.commit()
            await self.db.refresh(log)
        return ChangePreferenceLogResponse.from_orm(log)
