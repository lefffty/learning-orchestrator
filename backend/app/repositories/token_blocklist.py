from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.token_blocklist import TokenBlockList


class TokenBlockListRepository:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_jti(self, jti: str) -> TokenBlockList | None:
        async with self._session.begin():
            stmt = select(TokenBlockList).where(TokenBlockList.jti == jti)
            token = await self._session.execute(stmt)
        return token.scalars().first()

    async def get_count(self) -> int:
        async with self._session.begin():
            stmt = select(func.count()).select_from(TokenBlockList)
            result = await self._session.execute(stmt)
        return result.scalars().first()

    async def create(self, jti: str) -> TokenBlockList | None:
        try:
            token = TokenBlockList(jti=jti)
            self._session.add(token)
            await self._session.commit()
        except Exception:
            await self._session.rollback()
