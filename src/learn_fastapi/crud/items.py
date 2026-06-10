"""CRUD operations for Item resources using async SQLAlchemy."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from learn_fastapi.db.models import ItemModel
from learn_fastapi.models.item import ItemCreate, ItemUpdate


async def get_items(session: AsyncSession, skip: int = 0, limit: int = 100) -> list[ItemModel]:
    """Fetch a paginated list of items."""
    result = await session.execute(select(ItemModel).offset(skip).limit(limit))
    return list(result.scalars().all())


async def get_item(session: AsyncSession, item_id: int) -> ItemModel | None:
    """Fetch a single item by ID, or None if not found."""
    return await session.get(ItemModel, item_id)


async def create_item(session: AsyncSession, item_in: ItemCreate) -> ItemModel:
    """Create a new item in the database."""
    db_item = ItemModel(
        name=item_in.name,
        description=item_in.description,
        price=item_in.price,
    )
    session.add(db_item)
    await session.flush()
    await session.refresh(db_item)
    return db_item


async def update_item(session: AsyncSession, db_item: ItemModel, item_in: ItemUpdate) -> ItemModel:
    """Update an existing item with only the provided fields."""
    update_data = item_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_item, field, value)
    session.add(db_item)
    await session.flush()
    await session.refresh(db_item)
    return db_item


async def delete_item(session: AsyncSession, db_item: ItemModel) -> None:
    """Delete an item from the database."""
    await session.delete(db_item)
    await session.flush()
