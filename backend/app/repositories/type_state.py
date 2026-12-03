from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.type_state import TypeState


class TypeStateRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, state_id: int) -> Optional[TypeState]:
        stmt = select(TypeState).where(TypeState.state_id == state_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()
