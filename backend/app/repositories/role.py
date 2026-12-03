from typing import List, Optional

from sqlalchemy import delete, exists, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.person_role import PersonRole
from app.models.role import Role
from app.schemas.role import RoleCreate, RoleUpdate


class RoleRepository:
    def __init__(self, db: AsyncSession):
        self._db = db

    async def get_admin_id(self) -> Optional[int]:
        stmt = select(Role.role_id).where(Role.name == "admin")
        result = await self._db.execute(stmt)
        return result.scalars().first()

    async def get_all(self, skip: int = 0, limit: int = 100) -> List[Role]:
        stmt = select(Role).order_by(Role.role_id).offset(skip).limit(limit)
        result = await self._db.execute(stmt)
        return list(result.scalars().all())

    async def get_by_id(self, role_id: int) -> Optional[Role]:
        stmt = select(Role).where(Role.role_id == role_id)
        result = await self._db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_existing_ids(self, role_ids: list[int]) -> set[int]:
        stmt = select(Role.role_id).where(Role.role_id.in_(role_ids))
        result = await self._db.execute(stmt)
        return set(result.scalars().all())

    async def get_by_name(self, name: str) -> Optional[Role]:
        stmt = select(Role).where(Role.name == name)
        result = await self._db.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, data: RoleCreate) -> Role:
        role = Role(name=data.name)
        self._db.add(role)
        await self._db.flush()
        return role

    async def update(self, role_id: int, data: RoleUpdate) -> Optional[Role]:
        update_data = data.model_dump(exclude_unset=True)
        if not update_data:
            return await self.get_by_id(role_id)

        stmt = (
            update(Role)
            .where(Role.role_id == role_id)
            .values(**update_data)
            .returning(Role)
        )
        result = await self._db.execute(stmt)
        await self._db.flush()
        return result.scalar_one_or_none()

    async def delete(self, role_id: int) -> bool:
        role = await self.get_by_id(role_id)
        if role is None:
            return False
        await self._db.delete(role)
        return True

    async def has_persons(self, role_id: int) -> bool:
        stmt = select(exists().where(PersonRole.role_id == role_id))
        result = await self._db.execute(stmt)
        return result.scalar_one()

    async def count_persons(self, role_id: int) -> int:
        stmt = select(func.count()).select_from(PersonRole).where(
            PersonRole.role_id == role_id
        )
        result = await self._db.execute(stmt)
        return result.scalar_one()