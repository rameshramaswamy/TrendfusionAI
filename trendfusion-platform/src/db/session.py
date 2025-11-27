from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from src.core.config import settings

# 1. Update Protocol to 'postgresql+asyncpg'
# The settings likely have "postgresql://...", so we might need to replace or update config
# Simplest way is to string replace or ensure config has the right scheme.
DATABASE_URL = (
    f"postgresql+asyncpg://{settings.POSTGRES_USER}:{settings.POSTGRES_PASSWORD}"
    f"@{settings.POSTGRES_SERVER}/{settings.POSTGRES_DB}"
)

# 2. Create Async Engine
engine = create_async_engine(
    DATABASE_URL,
    echo=False, # Set to True if you want to see SQL queries in logs
    pool_size=20,
    max_overflow=10,
    pool_timeout=30,
    pool_pre_ping=True,
    # orjson isn't strictly needed here for the driver, but good for JSON columns later
)

# 3. Create Async Session Factory
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False # Optimization: prevents implicit IO refreshes
)

# 4. Dependency for API Endpoints (The "yield" must be async)
async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()