"""FastAPI application instance and lifespan management."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.docs import get_redoc_html, get_swagger_ui_html
from fastapi.responses import HTMLResponse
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

_THEME_INIT_SCRIPT = (
    "<script>(function(){"
    'var t=localStorage.getItem("theme");'
    "if(!t)t=window.matchMedia"
    '("(prefers-color-scheme:dark)").matches'
    '?("dark"):("light");'
    "document.documentElement.setAttribute"
    '("data-theme",t)})();</script>'
)

_SUN_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18"'
    ' viewBox="0 0 24 24" fill="none" stroke="currentColor"'
    ' stroke-width="2" stroke-linecap="round"'
    ' stroke-linejoin="round">'
    '<circle cx="12" cy="12" r="5"/>'
    '<line x1="12" y1="1" x2="12" y2="3"/>'
    '<line x1="12" y1="21" x2="12" y2="23"/>'
    '<line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/>'
    '<line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/>'
    '<line x1="1" y1="12" x2="3" y2="12"/>'
    '<line x1="21" y1="12" x2="23" y2="12"/>'
    '<line x1="4.22" y1="19.78" x2="5.64" y2="18.36"/>'
    '<line x1="18.36" y1="5.64" x2="19.78" y2="4.22"/>'
    "</svg>"
)

_MOON_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18"'
    ' viewBox="0 0 24 24" fill="none" stroke="currentColor"'
    ' stroke-width="2" stroke-linecap="round"'
    ' stroke-linejoin="round">'
    '<path d="M21 12.79A9 9 0 1 1 11.21 3'
    ' 7 7 0 0 0 21 12.79z"/>'
    "</svg>"
)

_THEME_TOGGLE_HTML = (
    '<div class="docs-toolbar">'
    '<button onclick="(function(){'
    "var c=document.documentElement.getAttribute('data-theme');"
    "var n=c==='dark'?'light':'dark';"
    "document.documentElement.setAttribute('data-theme',n);"
    'localStorage.setItem(\'theme\',n)})()"'
    ' aria-label="切换主题">'
    f'<span class="theme-icon-light">{_SUN_SVG}</span>'
    f'<span class="theme-icon-dark">{_MOON_SVG}</span>'
    "</button>"
    "</div>"
)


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
        docs_url=None,
        redoc_url=None,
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

    # Custom docs endpoints with theme toggle
    @app.get("/docs", include_in_schema=False)
    async def custom_swagger_ui_html() -> HTMLResponse:
        openapi_url = app.openapi_url
        assert openapi_url is not None  # noqa: S101
        html = get_swagger_ui_html(openapi_url=openapi_url, title=f"{app.title} - Swagger UI")
        content = bytes(html.body).decode()
        # Inject theme init, toggle button, and dark mode CSS
        content = content.replace("<head>", "<head>" + _THEME_INIT_SCRIPT)
        content = content.replace(
            "</head>",
            '<link rel="stylesheet" href="/static/docs_theme.css"></head>',
        )
        content = content.replace("<body>", "<body>" + _THEME_TOGGLE_HTML)
        return HTMLResponse(content=content)

    @app.get("/redoc", include_in_schema=False)
    async def custom_redoc_html() -> HTMLResponse:
        openapi_url = app.openapi_url
        assert openapi_url is not None  # noqa: S101
        html = get_redoc_html(openapi_url=openapi_url, title=f"{app.title} - ReDoc")
        content = bytes(html.body).decode()
        content = content.replace("<head>", "<head>" + _THEME_INIT_SCRIPT)
        content = content.replace(
            "</head>",
            '<link rel="stylesheet" href="/static/docs_theme.css"></head>',
        )
        content = content.replace("<body>", "<body>" + _THEME_TOGGLE_HTML)
        return HTMLResponse(content=content)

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
