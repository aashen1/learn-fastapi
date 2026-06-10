"""Custom middleware: request timing and CORS."""

from __future__ import annotations

import time

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

from learn_fastapi.core import get_logger


class TimingMiddleware(BaseHTTPMiddleware):
    """Middleware that logs request processing time."""

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        start = time.perf_counter()
        response = await call_next(request)
        elapsed = time.perf_counter() - start

        logger = get_logger(__name__)
        logger.info(
            "request",
            method=request.method,
            path=request.url.path,
            status=response.status_code,
            elapsed_ms=round(elapsed * 1000, 2),
        )
        response.headers["X-Process-Time"] = str(round(elapsed * 1000, 2))
        return response
