"""CRUD operations for User resources."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from learn_fastapi.auth.password import hash_password, verify_password
from learn_fastapi.db.user_model import UserModel
from learn_fastapi.models.user import UserCreate


async def get_user_by_username(session: AsyncSession, username: str) -> UserModel | None:
    """Fetch a user by username."""
    result = await session.execute(select(UserModel).where(UserModel.username == username))
    return result.scalar_one_or_none()


async def create_user(session: AsyncSession, user_in: UserCreate) -> UserModel:
    """Create a new user with hashed password."""
    db_user = UserModel(
        username=user_in.username,
        hashed_password=hash_password(user_in.password),
    )
    session.add(db_user)
    await session.flush()
    await session.refresh(db_user)
    return db_user


async def authenticate_user(session: AsyncSession, username: str, password: str) -> UserModel | None:
    """Verify username/password. Returns the user if valid, None otherwise."""
    user = await get_user_by_username(session, username)
    if user is None:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user
