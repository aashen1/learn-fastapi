"""FastAPI application instance and lifespan management."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from learn_fastapi.config import get_settings
from learn_fastapi.core import configure_logging, get_logger


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Manage application startup and shutdown events."""
    settings = get_settings()
    configure_logging()
    logger = get_logger(__name__)
    logger.info("starting", app=settings.app_name, version=settings.app_version, env=settings.app_env)
    yield
    logger.info("shutting down", app=settings.app_name)


def create_app() -> FastAPI:
    """Application factory: create and configure the FastAPI instance."""
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        lifespan=lifespan,
    )
    return app


app = create_app()
