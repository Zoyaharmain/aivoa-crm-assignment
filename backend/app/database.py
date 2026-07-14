import logging
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

from app.config import settings

# Setup database logger for tracking pool statistics and queries during debug mode
logger = logging.getLogger("database")

# Create the asynchronous engine using the asyncpg driver defined in the environment
# We leverage pooling arguments to handle high concurrent API workloads cleanly
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,  # Log SQL statements to stdout when DEBUG is active
    pool_size=20,         # Core size of the connection pool
    max_overflow=10,      # Allow burst connections up to 30 under heavy concurrent load
    pool_timeout=30,      # Seconds to wait before throwing a timeout error
    pool_recycle=1800,    # Recycle connections every 30 minutes to mitigate memory bloat
)

# Instantiate the session maker configured for non-blocking asynchronous operations
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,  # Essential for modern async workflows to prevent implicit lazy loading
)


class Base(DeclarativeBase):
    """
    Unified declarative base class for all application database models.
    Leverages SQLAlchemy 2.0 Registry configurations natively.
    """
    pass


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency provider that yields an asynchronous database session.
    Ensures that connections are cleanly closed or rolled back under all circumstances,
    preventing context pooling leaks during long-running LangGraph executions.
    """
    session: AsyncSession = AsyncSessionLocal()
    try:
        yield session
    except Exception as e:
        logger.error(f"Database transaction error encountered: {str(e)}")
        await session.rollback()
        raise
    finally:
        await session.close()