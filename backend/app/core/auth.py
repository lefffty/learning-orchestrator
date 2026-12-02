from authx import AuthX, AuthXConfig
from fastapi import FastAPI
from sqlalchemy import select

from app.core.settings import get_settings
from app.db.session import AsyncSessionLocal
from app.models.token_blocklist import TokenBlockList


async def is_token_in_blocklist(jti: str) -> bool:
    async with AsyncSessionLocal() as session:
        stmt = select(TokenBlockList).where(TokenBlockList.jti == jti)
        result = await session.execute(stmt)
    return result.scalar_one_or_none() is not None


config = AuthXConfig(
    JWT_SECRET_KEY=get_settings().jwt_secret_key,
    JWT_TOKEN_LOCATION=["headers"],
)

auth = AuthX(config)

auth.set_callback_token_blocklist(is_token_in_blocklist)


def register_auth_headers(app: FastAPI):
    auth.handle_errors(app)
