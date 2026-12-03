from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.type_decision import TypeDecision
from app.schemas.template_definition import TypeDecisionCreate


class TypeDecisionRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, decision_id: int) -> Optional[TypeDecision]:
        stmt = select(TypeDecision).where(TypeDecision.decision_id == decision_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[TypeDecision]:
        stmt = select(TypeDecision).order_by(TypeDecision.decision_id).offset(skip).limit(limit)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_by_name(self, name: str) -> Optional[TypeDecision]:
        stmt = select(TypeDecision).where(TypeDecision.name == name)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_existing_ids(self, decision_ids: list[int]) -> set[int]:
        stmt = select(TypeDecision.decision_id).where(
            TypeDecision.decision_id.in_(decision_ids)
        )
        result = await self.db.execute(stmt)
        return set(result.scalars().all())

    async def create(self, data: TypeDecisionCreate) -> TypeDecision:
        decision = TypeDecision(name=data.name, short_name=data.short_name)
        self.db.add(decision)
        await self.db.flush()
        return decision
