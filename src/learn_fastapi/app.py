"""FastAPI application instance and lifespan management."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from learn_fastapi.config import get_settings
from learn_fastapi.core import configure_logging, get_logger
from learn_fastapi.db.base import Base
from learn_fastapi.db.engine import get_engine
from learn_fastapi.db.models import ItemModel  # noqa: F401 ensure table is registered
from learn_fastapi.db.user_model import UserModel  # noqa: F401 ensure table is registered
from learn_fastapi.exceptions import register_exception_handlers
from learn_fastapi.middleware import TimingMiddleware
from learn_fastapi.routers import items_router
from learn_fastapi.routers.auth import router as auth_router
from learn_fastapi.routers.upload import router as upload_router
from learn_fastapi.routers.ws import router as ws_router
from learn_fastapi.tutorial.router import router as tutorial_router


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Manage application startup and shutdown events."""
    settings = get_settings()
    configure_logging()
    logger = get_logger(__name__)

    # Create database tables (for dev; use Alembic migrations in production)
    engine = get_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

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

    # Middleware (order matters: added first = outermost layer)
    app.add_middleware(TimingMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Restrict in production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Exception handlers
    register_exception_handlers(app)

    # Health check
    @app.get("/health", tags=["health"])
    def health_check() -> dict[str, str]:
        return {"status": "ok"}

    # Register routers
    app.include_router(items_router)
    app.include_router(auth_router)
    app.include_router(upload_router)
    app.include_router(ws_router)

    # Tutorial pages (must be after API routers so /docs, /redoc still work)
    app.include_router(tutorial_router)

    # Static files for tutorial CSS/JS
    static_dir = Path(__file__).resolve().parent / "static"
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

    return app


app = create_app()
