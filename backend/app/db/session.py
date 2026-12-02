from app.db.engine import AsyncSessionLocal


async def get_session():
    async with AsyncSessionLocal() as session:
        yield session
