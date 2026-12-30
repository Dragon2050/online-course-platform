from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import get_settings

# The LIBRARY BUILDING: one shared connection pool to PostgreSQL.
# Built once when the app starts (slow), then reused by every request (fast).
engine = create_async_engine(get_settings().database_url)

# The FRONT DESK: hands out a new library card (session) to each visitor.
# expire_on_commit=False -> after saving, you can still read the saved data.
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)


# The DOOR GUARD: FastAPI calls this for every request that needs the database.
async def get_db_session() -> AsyncGenerator[AsyncSession]:
    async with SessionLocal() as session:  # give the visitor a card...
        yield session  # ...the route uses it...
    # ...and when the route is done, "async with" takes the card back (closes it),
    # even if an error happened. No route ever has to remember to close it.
