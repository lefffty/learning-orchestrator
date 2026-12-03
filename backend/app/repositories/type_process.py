from typing import List, Optional

from sqlalchemy import delete, exists, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.process import Process
from app.models.type_process import TypeProcess
from app.schemas.type_process import TypeProcessCreate, TypeProcessUpdate


class TypeProcessRepository:
    def __init__(self, db: AsyncSession):
        self._db = db

    async def get_all(
        self, skip: int = 0, limit: int = 100, is_admin: bool = False
    ) -> List[TypeProcess]:
        stmt = select(TypeProcess)

        if not is_admin:
            stmt = stmt.where(TypeProcess.is_published == True)

        stmt = stmt.order_by(TypeProcess.type_process_id).offset(skip).limit(limit)
        result = await self._db.execute(stmt)
        return list(result.scalars().all())

    async def get_by_id(self, process_id: int) -> Optional[TypeProcess]:
        stmt = select(TypeProcess).where(TypeProcess.type_process_id == process_id)
        result = await self._db.execute(stmt)
        return result.scalar_one_or_none()

    async def has_instances(self, process_id: int) -> bool:
        stmt = select(exists().where(Process.type_process_id == process_id))
        result = await self._db.execute(stmt)
        return result.scalar_one()

    async def create(self, data: TypeProcessCreate) -> TypeProcess:
        process = TypeProcess(
            name=data.name,
            short_name=data.short_name,
            version=data.version,
            is_published=data.is_published,
        )
        self._db.add(process)
        await self._db.flush()
        return process

    async def update(
        self, process_id: int, data: TypeProcessUpdate
    ) -> Optional[TypeProcess]:
        update_data = data.model_dump(exclude_unset=True)
        if not update_data:
            return await self.get_by_id(process_id)

        stmt = (
            update(TypeProcess)
            .where(TypeProcess.type_process_id == process_id)
            .values(**update_data)
            .returning(TypeProcess)
        )
        result = await self._db.execute(stmt)
        await self._db.flush()
        return result.scalar_one_or_none()

    async def delete(self, process_id: int) -> bool:
        stmt = delete(TypeProcess).where(TypeProcess.type_process_id == process_id)
        result = await self._db.execute(stmt)
        return result.rowcount > 0
    