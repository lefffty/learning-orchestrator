import inspect

import pytest_asyncio
from factory.alchemy import SQLAlchemyModelFactory
from sqlalchemy.ext.asyncio import (AsyncSession, async_sessionmaker,
                                    create_async_engine)
from sqlalchemy.pool import NullPool

import tests.factories as factories_module
from app.core.settings import get_settings
from app.models import Base


@pytest_asyncio.fixture(scope="session", loop_scope="session")
async def db_engine():
    engine = create_async_engine(
        get_settings().test_db_uri, poolclass=NullPool, echo=False
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield engine

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        
    await engine.dispose()


@pytest_asyncio.fixture(scope="function")
async def db_session(db_engine):
    connection = await db_engine.connect()
    transaction = await connection.begin()

    async_session_factory = async_sessionmaker(
        bind=connection,
        class_=AsyncSession,
        expire_on_commit=False,
        join_transaction_mode="create_savepoint",
    )

    async with async_session_factory() as session:
        yield session

    await transaction.rollback()
    await connection.close()


def get_factories_list() -> list[SQLAlchemyModelFactory]:
    factories = []

    for _, obj in inspect.getmembers(factories_module):
        if (
            inspect.isclass(obj)
            and issubclass(obj, SQLAlchemyModelFactory)
            and obj is not SQLAlchemyModelFactory
        ):
            factories.append(obj)

    return factories


@pytest_asyncio.fixture(autouse=True)
async def set_session(db_session):
    factories: list[SQLAlchemyModelFactory] = get_factories_list()
    for factory in factories:
        factory._meta.sqlalchemy_session = db_session
