"""Shared test fixtures."""

from __future__ import annotations

import asyncio

import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from learn_fastapi.app import app
from learn_fastapi.config import get_settings
from learn_fastapi.db.base import Base
from learn_fastapi.db.engine import get_db
from learn_fastapi.db.models import ItemModel  # noqa: F401 ensure table is registered
from learn_fastapi.db.user_model import UserModel  # noqa: F401 ensure table is registered

# All env vars that Settings reads; clearing them ensures each test
# starts from the declared defaults rather than inheriting the host
# environment.
_SETTINGS_ENV_KEYS = [
    "APP_NAME",
    "APP_ENV",
    "APP_DEBUG",
    "APP_VERSION",
    "LOG_LEVEL",
    "LOG_JSON",
    "DATABASE_URL",
    "SECRET_KEY",
]

# In-memory SQLite for testing
TEST_DATABASE_URL = "sqlite+aiosqlite://"
test_engine = create_async_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestSessionFactory = async_sessionmaker(test_engine, expire_on_commit=False)


async def override_get_db() -> AsyncSession:
    """Override get_db dependency with test database session."""
    async with TestSessionFactory() as session:
        yield session
        await session.commit()


# Override the dependency once
app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def _isolate_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    """Ensure every test starts with default Settings values."""
    for key in _SETTINGS_ENV_KEYS:
        monkeypatch.delenv(key, raising=False)
    get_settings.cache_clear()


@pytest.fixture(autouse=True)
def _setup_db() -> None:
    """Create tables before each test and drop them after."""
    async def _create_tables() -> None:
        async with test_engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    async def _drop_tables() -> None:
        async with test_engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)

    asyncio.get_event_loop().run_until_complete(_create_tables())
    yield
    asyncio.get_event_loop().run_until_complete(_drop_tables())
