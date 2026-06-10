"""Tests for item CRUD endpoints with database backend."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from learn_fastapi.app import app
from learn_fastapi.db.base import Base
from learn_fastapi.db.engine import get_db

# In-memory SQLite for testing
TEST_DATABASE_URL = "sqlite+aiosqlite://"
test_engine = create_async_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestSessionFactory = async_sessionmaker(test_engine, expire_on_commit=False)


async def override_get_db() -> AsyncSession:
    """Override get_db dependency with test database session.

    Unlike the production get_db, this does NOT auto-commit,
    because TestClient runs async routes in a way that may
    close the session before commit. Instead, we commit manually.
    """
    async with TestSessionFactory() as session:
        yield session
        await session.commit()


# Override the dependency before creating test client
app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def _setup_db() -> None:
    """Create tables before each test and drop them after.

    Uses the synchronous TestClient which triggers lifespan,
    so we only need to handle table cleanup here.
    """
    import asyncio

    async def _create_tables() -> None:
        async with test_engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    async def _drop_tables() -> None:
        async with test_engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)

    asyncio.get_event_loop().run_until_complete(_create_tables())
    yield
    asyncio.get_event_loop().run_until_complete(_drop_tables())


client = TestClient(app)


# --- Health check ---


def test_health_check() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


# --- Create ---


def test_create_item() -> None:
    response = client.post("/items/", json={"name": "Widget", "price": 9.99, "description": "A useful widget"})
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["name"] == "Widget"
    assert data["price"] == 9.99


def test_create_item_validation_error() -> None:
    response = client.post("/items/", json={"price": 9.99})
    assert response.status_code == 422


def test_create_item_price_must_be_positive() -> None:
    response = client.post("/items/", json={"name": "Bad", "price": -1})
    assert response.status_code == 422


def test_create_item_name_must_start_with_letter() -> None:
    response = client.post("/items/", json={"name": "123Widget", "price": 9.99})
    assert response.status_code == 422


# --- List ---


def test_list_items_empty() -> None:
    response = client.get("/items/")
    assert response.status_code == 200
    assert response.json() == []


def test_list_items_with_data() -> None:
    client.post("/items/", json={"name": "Alpha", "price": 1.0, "description": "First item here"})
    client.post("/items/", json={"name": "Beta", "price": 2.0, "description": "Second item here"})
    response = client.get("/items/")
    assert len(response.json()) == 2


def test_list_items_pagination() -> None:
    for i in range(5):
        client.post("/items/", json={"name": f"Item {i}", "price": float(i), "description": f"Item number {i}"})
    response = client.get("/items/", params={"skip": 2, "limit": 2})
    assert len(response.json()) == 2


# --- Get ---


def test_get_item() -> None:
    client.post("/items/", json={"name": "Widget", "price": 9.99})
    response = client.get("/items/1")
    assert response.status_code == 200
    assert response.json()["name"] == "Widget"


def test_get_item_not_found() -> None:
    response = client.get("/items/999")
    assert response.status_code == 404


# --- Update ---


def test_update_item() -> None:
    client.post("/items/", json={"name": "Widget", "price": 9.99})
    response = client.put("/items/1", json={"name": "Updated Widget"})
    assert response.status_code == 200
    assert response.json()["name"] == "Updated Widget"
    assert response.json()["price"] == 9.99


def test_update_item_not_found() -> None:
    response = client.put("/items/999", json={"name": "Nope"})
    assert response.status_code == 404


def test_update_item_partial() -> None:
    client.post("/items/", json={"name": "Widget", "price": 9.99})
    response = client.put("/items/1", json={"price": 14.99})
    assert response.json()["price"] == 14.99
    assert response.json()["name"] == "Widget"


# --- Delete ---


def test_delete_item() -> None:
    client.post("/items/", json={"name": "Widget", "price": 9.99})
    response = client.delete("/items/1")
    assert response.status_code == 204
    assert client.get("/items/1").status_code == 404


def test_delete_item_not_found() -> None:
    response = client.delete("/items/999")
    assert response.status_code == 404
