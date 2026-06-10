"""Authentication routes: register and login."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from learn_fastapi.auth.dependencies import get_current_user
from learn_fastapi.auth.jwt import create_access_token
from learn_fastapi.crud.users import authenticate_user, create_user, get_user_by_username
from learn_fastapi.db.engine import get_db
from learn_fastapi.models.user import Token, UserCreate, UserResponse

router = APIRouter(prefix="/auth", tags=["auth"])

_dep_db = Depends(get_db)
_dep_current_user = Depends(get_current_user)


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_in: UserCreate, db: AsyncSession = _dep_db) -> UserResponse:
    """Register a new user."""
    existing = await get_user_by_username(db, user_in.username)
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username already registered",
        )
    user = await create_user(db, user_in)
    return UserResponse.model_validate(user)


@router.post("/token", response_model=Token)
async def login(user_in: UserCreate, db: AsyncSession = _dep_db) -> Token:
    """Authenticate and return a JWT token (OAuth2 Password Flow)."""
    user = await authenticate_user(db, user_in.username, user_in.password)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(data={"sub": user.username})
    return Token(access_token=access_token)


@router.get("/me", response_model=UserResponse)
async def read_me(current_user: UserResponse = _dep_current_user) -> UserResponse:
    """Get the current authenticated user."""
    return current_user
