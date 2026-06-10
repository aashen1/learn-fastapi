"""Tests for authentication endpoints."""

from __future__ import annotations

from fastapi.testclient import TestClient

from learn_fastapi.app import app

client = TestClient(app)


# --- Register ---


def test_register() -> None:
    response = client.post("/auth/register", json={"username": "testuser", "password": "test1234"})
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == "testuser"
    assert "id" in data
    assert "password" not in data
    assert "hashed_password" not in data


def test_register_duplicate_username() -> None:
    client.post("/auth/register", json={"username": "testuser", "password": "test1234"})
    response = client.post("/auth/register", json={"username": "testuser", "password": "other1234"})
    assert response.status_code == 409


def test_register_short_password() -> None:
    response = client.post("/auth/register", json={"username": "testuser", "password": "short"})
    assert response.status_code == 422


def test_register_password_no_digit() -> None:
    response = client.post("/auth/register", json={"username": "testuser", "password": "allletters"})
    assert response.status_code == 422


# --- Login ---


def test_login() -> None:
    client.post("/auth/register", json={"username": "testuser", "password": "test1234"})
    response = client.post("/auth/token", json={"username": "testuser", "password": "test1234"})
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_password() -> None:
    client.post("/auth/register", json={"username": "testuser", "password": "test1234"})
    response = client.post("/auth/token", json={"username": "testuser", "password": "wrong1234"})
    assert response.status_code == 401


def test_login_nonexistent_user() -> None:
    response = client.post("/auth/token", json={"username": "nobody", "password": "test1234"})
    assert response.status_code == 401


# --- Get current user ---


def test_get_me() -> None:
    client.post("/auth/register", json={"username": "testuser", "password": "test1234"})
    token_resp = client.post("/auth/token", json={"username": "testuser", "password": "test1234"})
    token = token_resp.json()["access_token"]
    response = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json()["username"] == "testuser"


def test_get_me_no_token() -> None:
    response = client.get("/auth/me")
    assert response.status_code == 401


def test_get_me_invalid_token() -> None:
    response = client.get("/auth/me", headers={"Authorization": "Bearer invalidtoken"})
    assert response.status_code == 401
