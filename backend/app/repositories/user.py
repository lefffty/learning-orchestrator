import logging

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.person import Person as User

logger = logging.getLogger(__name__)


class UserRepository:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_count(self):
        async with self._session.begin():
            stmt = select(func.count()).select_from(User)
            result = await self._session.execute(stmt)
        return result.scalars().first()

    async def get_by_id(self, user_id: int) -> User | None:
        async with self._session.begin():
            stmt = (
                select(User)
                .where(User.person_id == user_id)
            )
            result = await self._session.execute(stmt)
        return result.scalars().first()

    async def get_by_email(self, email: str) -> User | None:
        async with self._session.begin():
            try:
                stmt = select(User).where(User.email == email)
                result = await self._session.execute(stmt)
            except Exception as e:
                logger.exception("Произошла ошибка БД при извлечении пользователя")
                raise e
        return result.scalars().first()

    async def create(
        self,
        user: User
    ) -> User:
        try:
            self._session.add(user)
            await self._session.commit()
            logger.info("Создан пользователь с id=%d", user.person_id)
            return user
        except Exception as e:
            logger.exception("Произошла ошибка БД при создании пользователя %s", user.email)
            raise e
