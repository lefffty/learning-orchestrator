import inspect
from unittest.mock import MagicMock

import httpx
import pytest
import pytest_asyncio
from factory.alchemy import SQLAlchemyModelFactory
from passlib.context import CryptContext
from sqlalchemy.ext.asyncio import (AsyncSession, async_sessionmaker,
                                    create_async_engine)
from sqlalchemy.pool import NullPool

import tests.factories as factories_module
from app.core.settings import get_settings
from app.db.session import get_session
from app.main import app
from app.models import Base
from app.repositories.token_blocklist import TokenBlockListRepository
from app.repositories.user import UserRepository
from app.services.auth import AuthService
from tests.factories import PersonFactory as UserFactory

HASHED_VALUE = "f57ae3de5b14e2481d68de5f8a3080b22f0c0004d871e0b7b2bfff9b8e65749d"

TEST_EMAIL = "brigante2004@yandex.ru"
TEST_PASSWORD = "test_password1234"
bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
HASHED_TEST_PASSWORD = bcrypt_context.hash(TEST_PASSWORD)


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


@pytest.fixture
async def client(db_session):
    async def _override_get_session():
        yield db_session

    app.dependency_overrides[get_session] = _override_get_session

    transport = httpx.ASGITransport(app=app)

    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        yield client

    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def test_user(db_session):
    user = UserFactory(email=TEST_EMAIL, password_hash=HASHED_TEST_PASSWORD)
    db_session.add(user)
    await db_session.commit()
    return user


@pytest_asyncio.fixture
def user_credentials():
    return {
        "username": TEST_EMAIL,
        "password": TEST_PASSWORD,
    }


@pytest.fixture
def user_repo(db_session):
    return UserRepository(db_session)


@pytest_asyncio.fixture
def token_blocklist_repo(db_session):
    return TokenBlockListRepository(db_session)


@pytest.fixture
def mock_bcrypt_context():
    mock = MagicMock()
    mock.hash.return_value = HASHED_VALUE
    mock.verify.return_value = True
    return mock


@pytest.fixture
def mock_authx():
    mock = MagicMock()
    mock.create_access_token.return_value = "my_token"
    return mock


@pytest.fixture(autouse=True)
def auth_service(user_repo, mock_authx, mock_bcrypt_context):
    return AuthService(user_repo, mock_bcrypt_context, mock_authx)
