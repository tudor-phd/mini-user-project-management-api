"""Shared pytest fixtures.

The suite runs against an in-memory SQLite database (via ``aiosqlite``) so it is
fast and needs no external services. The production ``get_session`` dependency is
overridden to use the test session, demonstrating how dependency injection makes
the app easy to test in isolation.
"""

from collections.abc import AsyncGenerator

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import event
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool
from sqlmodel import SQLModel
from sqlmodel.ext.asyncio.session import AsyncSession

# Import models so their tables are registered on SQLModel.metadata before we
# call create_all below.
from app import models  # noqa: F401
from app.core.database import get_session
from app.main import create_app


@pytest.fixture
async def engine() -> AsyncGenerator:
    """Provide a fresh in-memory database engine per test (full isolation)."""
    test_engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        # A single shared connection keeps the in-memory DB alive for the test.
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    # SQLite does not enforce foreign keys (and thus ON DELETE CASCADE) unless
    # this pragma is enabled per connection. Turning it on lets us verify the
    # cascade-delete behaviour in tests, matching PostgreSQL's semantics.
    @event.listens_for(test_engine.sync_engine, "connect")
    def _enable_sqlite_fks(dbapi_connection, _connection_record) -> None:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    async with test_engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)

    yield test_engine

    await test_engine.dispose()


@pytest.fixture
async def client(engine) -> AsyncGenerator[AsyncClient, None]:
    """Provide an HTTP client wired to the app with an overridden DB session."""
    session_factory = async_sessionmaker(
        bind=engine, class_=AsyncSession, expire_on_commit=False, autoflush=False
    )

    async def _override_get_session() -> AsyncGenerator[AsyncSession, None]:
        """Test replacement for the production ``get_session`` dependency."""
        async with session_factory() as session:
            yield session

    app = create_app()
    app.dependency_overrides[get_session] = _override_get_session

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client

    app.dependency_overrides.clear()
