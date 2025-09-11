from typing import AsyncGenerator, Optional
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool
from app.core.config import settings

# Choose pool: for SQLite dev, NullPool avoids issues with aiosqlite and file locks
use_null_pool = settings.DATABASE_URL.startswith("sqlite")

if use_null_pool:
    # SQLite with aiosqlite - no pooling parameters
    engine = create_async_engine(
        settings.DATABASE_URL,
        echo=False,
        poolclass=NullPool,
        future=True,
    )
else:
    # PostgreSQL or other databases - can use pooling
    engine = create_async_engine(
        settings.DATABASE_URL,
        echo=False,
        pool_size=settings.DB_POOL_SIZE,
        max_overflow=settings.DB_MAX_OVERFLOW,
        future=True,
    )

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    expire_on_commit=False,
    autoflush=False,
    class_=AsyncSession,
)

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session

# Optional: simple init function to test connectivity in future phases
async def _test_connection() -> Optional[bool]:
    try:
        async with engine.begin() as conn:
            await conn.run_sync(lambda _: None)
        return True
    except Exception:
        return False
