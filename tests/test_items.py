"""Tests for item CRUD endpoints."""

from __future__ import annotations

from fastapi.testclient import TestClient

from learn_fastapi.app import app
from learn_fastapi.routers.items import _reset_store

client = TestClient(app)


def setup_function() -> None:
    """Reset in-memory store before each test."""
    _reset_store()


# --- Health check ---


def test_health_check() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


# --- Create ---


def test_create_item() -> None:
    response = client.post("/items/", json={"name": "Widget", "price": 9.99})
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["name"] == "Widget"
    assert data["price"] == 9.99
    assert data["description"] is None


def test_create_item_with_description() -> None:
    response = client.post("/items/", json={"name": "Gadget", "description": "Cool gadget", "price": 19.99})
    assert response.status_code == 201
    assert response.json()["description"] == "Cool gadget"


def test_create_item_validation_error() -> None:
    # Missing required field "name"
    response = client.post("/items/", json={"price": 9.99})
    assert response.status_code == 422


def test_create_item_price_must_be_positive() -> None:
    response = client.post("/items/", json={"name": "Bad", "price": -1})
    assert response.status_code == 422


# --- List ---


def test_list_items_empty() -> None:
    response = client.get("/items/")
    assert response.status_code == 200
    assert response.json() == []


def test_list_items_with_data() -> None:
    client.post("/items/", json={"name": "A", "price": 1.0})
    client.post("/items/", json={"name": "B", "price": 2.0})
    response = client.get("/items/")
    assert len(response.json()) == 2


def test_list_items_pagination() -> None:
    for i in range(5):
        client.post("/items/", json={"name": f"Item {i}", "price": float(i)})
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
    assert response.json()["price"] == 9.99  # unchanged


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
    # Verify it's gone
    assert client.get("/items/1").status_code == 404


def test_delete_item_not_found() -> None:
    response = client.delete("/items/999")
    assert response.status_code == 404
