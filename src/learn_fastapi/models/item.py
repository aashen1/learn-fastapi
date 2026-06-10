"""Pydantic schemas for Item resources.

Demonstrates:
- Multi-model pattern (Create / Update / Response)
- Field constraints and metadata
- Custom field_validator and model_validator
- Serialization control with model_dump()
"""

from __future__ import annotations

import re

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class ItemCreate(BaseModel):
    """Schema for creating a new item.

    All fields required except description.
    """

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(
        min_length=1,
        max_length=100,
        description="Item name, must start with a letter",
        examples=["Widget"],
    )
    description: str | None = Field(
        default=None,
        max_length=500,
        description="Optional item description",
        examples=["A useful widget"],
    )
    price: float = Field(gt=0, description="Price must be positive", examples=[9.99])
    tags: list[str] = Field(default_factory=list, description="List of tags")

    @field_validator("name")
    @classmethod
    def name_must_start_with_letter(cls, v: str) -> str:
        """Item name must start with an alphabetic character."""
        if not re.match(r"^[a-zA-Z]", v):
            msg = "Name must start with a letter"
            raise ValueError(msg)
        return v

    @field_validator("tags")
    @classmethod
    def tags_must_be_lowercase(cls, v: list[str]) -> list[str]:
        """All tags must be lowercase."""
        return [t.lower() for t in v]

    @model_validator(mode="after")
    def description_longer_than_name(self) -> ItemCreate:
        """If both name and description are set, description should be longer."""
        if self.description is not None and len(self.description) <= len(self.name):
            msg = "Description must be longer than name"
            raise ValueError(msg)
        return self


class ItemUpdate(BaseModel):
    """Schema for updating an existing item. All fields are optional.

    Only provided fields will be updated (partial update).
    """

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str | None = Field(default=None, min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=500)
    price: float | None = Field(default=None, gt=0)
    tags: list[str] | None = Field(default=None)

    @field_validator("name")
    @classmethod
    def name_must_start_with_letter(cls, v: str | None) -> str | None:
        if v is not None and not re.match(r"^[a-zA-Z]", v):
            msg = "Name must start with a letter"
            raise ValueError(msg)
        return v

    @field_validator("tags")
    @classmethod
    def tags_must_be_lowercase(cls, v: list[str] | None) -> list[str] | None:
        if v is not None:
            return [t.lower() for t in v]
        return v


class ItemResponse(BaseModel):
    """Schema for item responses returned to the client.

    Separated from create/update schemas to control what is exposed.
    Supports creation from SQLAlchemy ORM objects via from_attributes=True.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None
    price: float
