"""Pydantic schemas for User resources."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, field_validator


class UserCreate(BaseModel):
    """Schema for user registration."""

    model_config = ConfigDict(str_strip_whitespace=True)

    username: str = Field(min_length=3, max_length=50, description="Unique username")
    password: str = Field(min_length=8, max_length=128, description="Password (min 8 chars)")

    @field_validator("password")
    @classmethod
    def password_must_have_variety(cls, v: str) -> str:
        """Password must contain at least one letter and one digit."""
        has_letter = any(c.isalpha() for c in v)
        has_digit = any(c.isdigit() for c in v)
        if not (has_letter and has_digit):
            msg = "Password must contain at least one letter and one digit"
            raise ValueError(msg)
        return v


class UserResponse(BaseModel):
    """Schema for user responses. Never exposes the password hash."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str


class Token(BaseModel):
    """JWT token response."""

    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Data extracted from a JWT token."""

    username: str | None = None
