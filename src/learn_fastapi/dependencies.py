"""Shared FastAPI dependencies.

Dependencies are reusable components that FastAPI injects into route handlers
via Depends(). They run before the route handler and their return values
are passed as arguments.
"""

from __future__ import annotations

from dataclasses import dataclass

from fastapi import Query


@dataclass
class PaginationParams:
    """Common pagination parameters, reusable across list endpoints.

    Usage in a route::

        @router.get("/items/")
        def list_items(pagination: PaginationParams = Depends()):
            skip = pagination.skip
            limit = pagination.limit
    """

    skip: int = Query(default=0, ge=0, description="Number of records to skip")
    limit: int = Query(default=100, ge=1, le=1000, description="Max records to return")
