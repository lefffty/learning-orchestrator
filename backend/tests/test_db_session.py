from uuid import uuid4

import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.db.session import get_session
from app.models.token_blocklist import TokenBlockList


async def test_get_session_commits_after_successful_request(
    db_engine, monkeypatch
):
    async with db_engine.connect() as connection:
        outer_transaction = await connection.begin()
        session_factory = async_sessionmaker(
            bind=connection,
            class_=AsyncSession,
            expire_on_commit=False,
            join_transaction_mode="create_savepoint",
        )
        monkeypatch.setattr(
            "app.db.session.AsyncSessionLocal", session_factory
        )
        jti = uuid4().hex

        async for session in get_session():
            session.add(TokenBlockList(jti=jti))

        async with session_factory() as verification_session:
            token = await verification_session.scalar(
                select(TokenBlockList).where(TokenBlockList.jti == jti)
            )

        assert token is not None
        await outer_transaction.rollback()


async def test_get_session_rolls_back_when_request_fails(
    db_engine, monkeypatch
):
    async with db_engine.connect() as connection:
        outer_transaction = await connection.begin()
        session_factory = async_sessionmaker(
            bind=connection,
            class_=AsyncSession,
            expire_on_commit=False,
            join_transaction_mode="create_savepoint",
        )
        monkeypatch.setattr(
            "app.db.session.AsyncSessionLocal", session_factory
        )
        jti = uuid4().hex
        dependency = get_session()

        session = await dependency.__anext__()
        session.add(TokenBlockList(jti=jti))
        with pytest.raises(RuntimeError, match="request failed"):
            await dependency.athrow(RuntimeError("request failed"))

        async with session_factory() as verification_session:
            token = await verification_session.scalar(
                select(TokenBlockList).where(TokenBlockList.jti == jti)
            )

        assert token is None
        await outer_transaction.rollback()
