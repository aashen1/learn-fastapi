"""Item CRUD routes with in-memory storage.

Demonstrates dependency injection with PaginationParams.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status

from learn_fastapi.dependencies import PaginationParams
from learn_fastapi.models.item import ItemCreate, ItemResponse, ItemUpdate

router = APIRouter(prefix="/items", tags=["items"])

# Module-level Depends() to satisfy ruff B008
_dep_pagination = Depends(PaginationParams)

# In-memory store: maps item id to item dict
_items: dict[int, dict[str, object]] = {}
_next_id: int = 1


def _reset_store() -> None:
    """Reset the in-memory store. Used in tests."""
    global _next_id  # noqa: PLW0603
    _items.clear()
    _next_id = 1


@router.get("/", response_model=list[ItemResponse])
def list_items(pagination: PaginationParams = _dep_pagination) -> list[dict[str, object]]:
    """List all items with pagination via dependency injection."""
    items = list(_items.values())
    return items[pagination.skip : pagination.skip + pagination.limit]


@router.get("/{item_id}", response_model=ItemResponse)
def get_item(item_id: int) -> dict[str, object]:
    """Get a single item by ID."""
    if item_id not in _items:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    return _items[item_id]


@router.post("/", response_model=ItemResponse, status_code=status.HTTP_201_CREATED)
def create_item(item_in: ItemCreate) -> dict[str, object]:
    """Create a new item."""
    global _next_id  # noqa: PLW0603
    item = {"id": _next_id, **item_in.model_dump()}
    _items[_next_id] = item
    _next_id += 1
    return item


@router.put("/{item_id}", response_model=ItemResponse)
def update_item(item_id: int, item_in: ItemUpdate) -> dict[str, object]:
    """Update an existing item."""
    if item_id not in _items:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    existing = _items[item_id]
    update_data = item_in.model_dump(exclude_unset=True)
    existing.update(update_data)
    return existing


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(item_id: int) -> None:
    """Delete an item by ID."""
    if item_id not in _items:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    del _items[item_id]
