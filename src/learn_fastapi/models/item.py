"""Pydantic schemas for Item resources."""

from __future__ import annotations

from pydantic import BaseModel, Field


class ItemCreate(BaseModel):
    """Schema for creating a new item."""

    name: str = Field(min_length=1, max_length=100, examples=["Widget"])
    description: str | None = Field(default=None, max_length=500, examples=["A useful widget"])
    price: float = Field(gt=0, examples=[9.99])


class ItemUpdate(BaseModel):
    """Schema for updating an existing item. All fields are optional."""

    name: str | None = Field(default=None, min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=500)
    price: float | None = Field(default=None, gt=0)


class ItemResponse(BaseModel):
    """Schema for item responses returned to the client."""

    id: int
    name: str
    description: str | None
    price: float
