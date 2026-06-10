"""Item CRUD routes backed by SQLAlchemy database.

Demonstrates dependency injection with PaginationParams and get_db.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from learn_fastapi.crud import items as crud
from learn_fastapi.db.engine import get_db
from learn_fastapi.dependencies import PaginationParams
from learn_fastapi.models.item import ItemCreate, ItemResponse, ItemUpdate

router = APIRouter(prefix="/items", tags=["items"])

# Module-level Depends() to satisfy ruff B008
_dep_pagination = Depends(PaginationParams)
_dep_db = Depends(get_db)


@router.get("/", response_model=list[ItemResponse])
async def list_items(
    pagination: PaginationParams = _dep_pagination,
    db: AsyncSession = _dep_db,
) -> list[ItemResponse]:
    """List all items with pagination."""
    items = await crud.get_items(db, skip=pagination.skip, limit=pagination.limit)
    return [ItemResponse.model_validate(item) for item in items]


@router.get("/{item_id}", response_model=ItemResponse)
async def get_item(item_id: int, db: AsyncSession = _dep_db) -> ItemResponse:
    """Get a single item by ID."""
    item = await crud.get_item(db, item_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    return ItemResponse.model_validate(item)


@router.post("/", response_model=ItemResponse, status_code=status.HTTP_201_CREATED)
async def create_item(item_in: ItemCreate, db: AsyncSession = _dep_db) -> ItemResponse:
    """Create a new item."""
    item = await crud.create_item(db, item_in)
    return ItemResponse.model_validate(item)


@router.put("/{item_id}", response_model=ItemResponse)
async def update_item(item_id: int, item_in: ItemUpdate, db: AsyncSession = _dep_db) -> ItemResponse:
    """Update an existing item."""
    item = await crud.get_item(db, item_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    updated = await crud.update_item(db, item, item_in)
    return ItemResponse.model_validate(updated)


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_item(item_id: int, db: AsyncSession = _dep_db) -> None:
    """Delete an item by ID."""
    item = await crud.get_item(db, item_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    await crud.delete_item(db, item)
