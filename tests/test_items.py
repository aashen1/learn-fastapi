"""Tests for item CRUD endpoints and Pydantic validation."""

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
    assert data["tags"] == []


def test_create_item_with_description() -> None:
    response = client.post("/items/", json={"name": "Gadget", "description": "A really cool gadget", "price": 19.99})
    assert response.status_code == 201
    assert response.json()["description"] == "A really cool gadget"


def test_create_item_with_tags() -> None:
    response = client.post("/items/", json={"name": "Widget", "price": 9.99, "tags": ["ELECTRONICS", "Home"]})
    assert response.status_code == 201
    assert response.json()["tags"] == ["electronics", "home"]


def test_create_item_validation_error() -> None:
    response = client.post("/items/", json={"price": 9.99})
    assert response.status_code == 422


def test_create_item_price_must_be_positive() -> None:
    response = client.post("/items/", json={"name": "Bad", "price": -1})
    assert response.status_code == 422


def test_create_item_name_must_start_with_letter() -> None:
    response = client.post("/items/", json={"name": "123Widget", "price": 9.99})
    assert response.status_code == 422


def test_create_item_description_must_be_longer_than_name() -> None:
    response = client.post("/items/", json={"name": "Widget", "description": "Hi", "price": 9.99})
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


def test_update_item_tags() -> None:
    client.post("/items/", json={"name": "Widget", "price": 9.99})
    response = client.put("/items/1", json={"tags": ["SALE"]})
    assert response.json()["tags"] == ["sale"]


# --- Delete ---


def test_delete_item() -> None:
    client.post("/items/", json={"name": "Widget", "price": 9.99})
    response = client.delete("/items/1")
    assert response.status_code == 204
    assert client.get("/items/1").status_code == 404


def test_delete_item_not_found() -> None:
    response = client.delete("/items/999")
    assert response.status_code == 404
