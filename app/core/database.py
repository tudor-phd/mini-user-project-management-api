"""Async database engine, session factory and schema management.

This module owns the SQLAlchemy async engine and exposes:

* :func:`get_session` - a FastAPI dependency yielding a per-request
  :class:`~sqlalchemy.ext.asyncio.AsyncSession`.
* :func:`init_db` - creates the database schema on application startup.

Keeping this wiring in one place makes the data-access layer easy to reason
about and trivial to override in tests.
"""

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlmodel import SQLModel

# SQLModel's AsyncSession subclasses SQLAlchemy's and adds the typed ``.exec()``
# helper used throughout the repository layer.
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.config import get_settings

settings = get_settings()

# The engine manages a pool of connections and is created once per process.
# `future=True` is the default in SQLAlchemy 2.x; `echo` is driven by settings.
engine = create_async_engine(
    settings.database_url,
    echo=settings.db_echo,
    # Verify connections before using them; avoids errors from stale pooled
    # connections after the database restarts (common with docker-compose).
    pool_pre_ping=True,
)

# Session factory. `expire_on_commit=False` keeps ORM objects usable after a
# commit, which is important when we return them from request handlers.
async_session_factory = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


async def init_db() -> None:
    """Create all database tables defined by SQLModel metadata.

    This satisfies the requirement that the schema is created automatically on
    startup, with no manual migration step. Importing the models module ensures
    their tables are registered on ``SQLModel.metadata`` before ``create_all``.
    """
    # Imported here (not at module top) to avoid circular imports and to
    # guarantee the model classes are registered before we create the tables.
    from app import models  # noqa: F401  (import needed for side effects)

    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """Yield a database session scoped to a single request.

    Used as a FastAPI dependency. The session is always closed when the request
    finishes; on an unhandled error the transaction is rolled back so no partial
    writes leak between requests.
    """
    async with async_session_factory() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
