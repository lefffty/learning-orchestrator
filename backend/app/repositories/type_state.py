from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.type_state import TypeState
from app.schemas.template_definition import TypeStateCreate


class TypeStateRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, state_id: int) -> Optional[TypeState]:
        stmt = select(TypeState).where(TypeState.state_id == state_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[TypeState]:
        stmt = select(TypeState).order_by(TypeState.state_id).offset(skip).limit(limit)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_by_name(self, name: str) -> Optional[TypeState]:
        stmt = select(TypeState).where(TypeState.name == name)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_existing_ids(self, state_ids: list[int]) -> set[int]:
        stmt = select(TypeState.state_id).where(TypeState.state_id.in_(state_ids))
        result = await self.db.execute(stmt)
        return set(result.scalars().all())

    async def create(self, data: TypeStateCreate) -> TypeState:
        state = TypeState(name=data.name, short_name=data.short_name)
        self.db.add(state)
        await self.db.flush()
        return state
