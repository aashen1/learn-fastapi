"""LearnFastapi: A Python project."""

from importlib.metadata import PackageNotFoundError, version

from learn_fastapi.config import Settings, get_settings

try:
    __version__ = version("learn-fastapi")
except PackageNotFoundError:
    __version__ = "0.0.0"  # development mode fallback

__all__ = ["Settings", "__version__", "get_settings"]
