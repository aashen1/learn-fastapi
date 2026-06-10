"""Command-line entry point for the learn-fastapi package.

Run with ``python -m learn_fastapi`` to start the FastAPI dev server,
or use ``pixi run dev`` which calls uvicorn directly.
"""

from __future__ import annotations

import uvicorn


def main() -> None:
    """Entry point: start the uvicorn dev server."""
    uvicorn.run("learn_fastapi.app:app", reload=True, host="0.0.0.0", port=8000)


if __name__ == "__main__":
    main()
