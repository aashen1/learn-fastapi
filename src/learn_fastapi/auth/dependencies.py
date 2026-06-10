"""Authentication dependencies for FastAPI routes."""

from __future__ import annotations

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from learn_fastapi.auth.jwt import decode_access_token
from learn_fastapi.crud.users import get_user_by_username
from learn_fastapi.db.engine import get_db
from learn_fastapi.models.user import UserResponse

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")

_dep_db = Depends(get_db)


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = _dep_db,
) -> UserResponse:
    """Extract and validate the current user from the JWT token."""
    payload = decode_access_token(token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    username: str | None = payload.get("sub")  # type: ignore[assignment]
    if username is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = await get_user_by_username(db, username)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )
    return UserResponse.model_validate(user)
