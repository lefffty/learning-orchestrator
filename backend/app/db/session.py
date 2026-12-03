from app.db.engine import AsyncSessionLocal


async def get_session():
    async with AsyncSessionLocal() as session:
        async with session.begin():
            yield session
