"""Authentication package: JWT, password hashing, dependencies."""

from learn_fastapi.auth.dependencies import get_current_user, oauth2_scheme
from learn_fastapi.auth.jwt import create_access_token, decode_access_token
from learn_fastapi.auth.password import hash_password, verify_password

__all__ = [
    "create_access_token",
    "decode_access_token",
    "get_current_user",
    "hash_password",
    "oauth2_scheme",
    "verify_password",
]
