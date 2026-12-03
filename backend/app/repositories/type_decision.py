from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.type_decision import TypeDecision


class TypeDecisionRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, decision_id: int) -> Optional[TypeDecision]:
        stmt = select(TypeDecision).where(TypeDecision.decision_id == decision_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()
