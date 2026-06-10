"""Tests for the FastAPI application instance."""

from __future__ import annotations

from fastapi.testclient import TestClient

from learn_fastapi.app import app, create_app


def test_create_app_returns_fastapi_instance() -> None:
    """``create_app()`` returns a configured FastAPI application."""
    application = create_app()
    assert application.title == "learn-fastapi"


def test_app_has_lifespan() -> None:
    """The app instance has a lifespan handler configured."""
    assert app.router.lifespan_context is not None


def test_health_endpoint() -> None:
    """The application responds to a basic request."""
    client = TestClient(app)
    response = client.get("/docs")
    assert response.status_code == 200
