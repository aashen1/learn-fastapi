"""Smoke tests for the ``__main__`` entrypoint using ``pytest-mock``."""

from __future__ import annotations

from pytest_mock import MockerFixture

from learn_fastapi import __main__ as entry
from learn_fastapi.__main__ import main


def test_main_starts_uvicorn(mocker: MockerFixture) -> None:
    """``main()`` starts uvicorn with the FastAPI app."""
    uvicorn_spy = mocker.patch.object(entry, "uvicorn")

    main()

    uvicorn_spy.run.assert_called_once_with(
        "learn_fastapi.app:app",
        reload=True,
        reload_dirs=["src/learn_fastapi"],
        host="0.0.0.0",
        port=8000,
    )


def test_main_exposes_main() -> None:
    """The main module exposes ``main``."""
    assert callable(entry.main)
