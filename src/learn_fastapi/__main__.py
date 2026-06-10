"""Command-line entry point for the learn-fastapi package.

Run with ``python -m learn_fastapi`` to start the FastAPI server,
or use ``pixi run dev`` which calls uvicorn directly.
"""

from __future__ import annotations

import uvicorn

from learn_fastapi.config import get_settings


def main() -> None:
    """Entry point: start the uvicorn server.

    Reload is enabled only in development mode (``APP_ENV=development``).
    Production deployments should set ``APP_ENV=production`` to disable it.
    """
    settings = get_settings()
    is_dev = settings.app_env == "development"
    uvicorn.run(
        "learn_fastapi.app:app",
        reload=is_dev,
        reload_dirs=["src/learn_fastapi"] if is_dev else None,
        host="0.0.0.0",
        port=8000,
    )


if __name__ == "__main__":
    main()
