from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.role import Role


class RoleRepository:
    def __init__(self, db: AsyncSession):
        self._db = db

    async def get_admin_id(self) -> int:
        stmt = (
            select(Role.role_id).where(Role.name == "admin")
        )
        result = await self._db.execute(stmt)
        return result.scalars().first()
