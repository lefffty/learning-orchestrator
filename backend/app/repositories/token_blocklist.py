from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.token_blocklist import TokenBlockList


class TokenBlockListRepository:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_jti(self, jti: str) -> TokenBlockList | None:
        stmt = select(TokenBlockList).where(TokenBlockList.jti == jti)
        token = await self._session.execute(stmt)
        return token.scalars().first()

    async def get_count(self) -> int:
        stmt = select(func.count()).select_from(TokenBlockList)
        result = await self._session.execute(stmt)
        return result.scalars().first()

    async def create(self, jti: str) -> TokenBlockList:
        token = TokenBlockList(jti=jti)
        self._session.add(token)
        await self._session.flush()
        return token
