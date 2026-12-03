from typing import List, Optional

from sqlalchemy import delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.predicat import Predicat
from app.schemas.predicat import PredicatCreate, PredicatUpdate


class PredicatRepository:
    def __init__(self, db: AsyncSession):
        self._db = db

    async def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        state_id: Optional[int] = None,
        decision_id: Optional[int] = None,
    ) -> List[Predicat]:
        stmt = select(Predicat)

        if state_id is not None:
            stmt = stmt.where(Predicat.state_id == state_id)
        if decision_id is not None:
            stmt = stmt.where(Predicat.decision_id == decision_id)

        stmt = stmt.order_by(Predicat.predicate_id).offset(skip).limit(limit)
        result = await self._db.execute(stmt)
        return list(result.scalars().all())

    async def get_by_id(self, predicate_id: int) -> Optional[Predicat]:
        stmt = select(Predicat).where(Predicat.predicate_id == predicate_id)
        result = await self._db.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, data: PredicatCreate) -> Predicat:
        predicat = Predicat(**data.model_dump())
        self._db.add(predicat)
        await self._db.flush()
        return predicat

    async def update(
        self, predicate_id: int, data: PredicatUpdate
    ) -> Optional[Predicat]:
        update_data = data.model_dump(exclude_unset=True)
        if not update_data:
            return await self.get_by_id(predicate_id)

        stmt = (
            update(Predicat)
            .where(Predicat.predicate_id == predicate_id)
            .values(**update_data)
            .returning(Predicat)
        )
        result = await self._db.execute(stmt)
        await self._db.flush()
        return result.scalar_one_or_none()

    async def delete(self, predicate_id: int) -> bool:
        stmt = delete(Predicat).where(Predicat.predicate_id == predicate_id)
        result = await self._db.execute(stmt)
        return result.rowcount > 0
