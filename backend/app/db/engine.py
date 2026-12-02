from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.core.settings import get_settings

engine = create_async_engine(get_settings().db_uri, echo=True)

AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False, autoflush=True)
