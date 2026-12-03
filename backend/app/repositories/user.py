import logging
from typing import List, Optional

from sqlalchemy import delete, exists, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.person import Person as User
from app.models.person_role import PersonRole as UserRole
from app.schemas.person import PersonUpdate as UserUpdate

logger = logging.getLogger(__name__)


class UserRepository:
    def __init__(self, db: AsyncSession):
        self._db = db

    async def get_count(self) -> int:
        stmt = select(func.count()).select_from(User)
        result = await self._db.execute(stmt)
        return result.scalars().first()

    async def get_by_id(self, user_id: int) -> Optional[User]:
        stmt = (
            select(User)
            .where(User.person_id == user_id)
            .options(selectinload(User.person_roles).selectinload(UserRole.role))
        )
        result = await self._db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_email(self, email: str) -> Optional[User]:
        try:
            stmt = select(User).where(User.email == email)
            result = await self._db.execute(stmt)
        except Exception as e:
            logger.exception("Произошла ошибка БД при извлечении пользователя")
            raise e
        return result.scalars().first()

    async def has_role(self, user_id: int, role_id: int) -> bool:
        stmt = select(
            exists()
            .where(
                UserRole.person_id == user_id,
                UserRole.role_id == role_id,
            )
        )
        result = await self._db.execute(stmt)
        return result.scalar_one()

    async def create(
        self,
        user: User
    ) -> User:
        try:
            self._db.add(user)
            await self._db.flush()
            logger.info("Создан пользователь с id=%d", user.person_id)
            return user
        except Exception as e:
            logger.exception("Произошла ошибка БД при создании пользователя %s", user.email)
            raise e

    async def update(self, person_id: int, person_data: UserUpdate) -> Optional[User]:
        update_data = person_data.model_dump(exclude_unset=True)
        if not update_data:
            return await self.get_by_id(person_id)

        stmt = (
            update(User)
            .where(User.person_id == person_id)
            .values(**update_data)
            .returning(User)
        )
        result = await self._db.execute(stmt)
        await self._db.flush()
        return result.scalar_one_or_none()

    async def replace_roles(self, person_id: int, role_ids: set[int]) -> Optional[User]:
        person = await self.get_by_id(person_id)
        if person is None:
            return None

        current_roles = {person_role.role_id for person_role in person.person_roles}
        for person_role in list(person.person_roles):
            if person_role.role_id not in role_ids:
                person.person_roles.remove(person_role)

        for role_id in role_ids - current_roles:
            person.person_roles.append(UserRole(person_id=person_id, role_id=role_id))

        await self._db.flush()
        return await self.get_by_id(person_id)

    async def delete(self, person_id: int) -> bool:
        stmt = delete(User).where(User.person_id == person_id)
        result = await self._db.execute(stmt)
        return result.rowcount > 0

    async def get_all(self, skip: int = 0, limit: int = 100) -> List[User]:
        stmt = (
            select(User)
            .options(selectinload(User.person_roles).selectinload(UserRole.role))
            .offset(skip)
            .limit(limit)
        )
        result = await self._db.execute(stmt)
        return list(result.scalars().all())
