"""File upload route."""

from __future__ import annotations

import os
import uuid

from fastapi import APIRouter, UploadFile

router = APIRouter(prefix="/upload", tags=["upload"])

UPLOAD_DIR = "uploads"


@router.post("/")
async def upload_file(file: UploadFile) -> dict[str, str]:
    """Upload a file and return its stored filename.

    UploadFile is a SpooledTemporaryFile wrapper:
    - Files < 2MB are kept in memory
    - Larger files are written to disk
    """
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    # Generate unique filename to avoid collisions
    ext = os.path.splitext(file.filename or "unknown")[1]
    stored_name = f"{uuid.uuid4().hex}{ext}"
    stored_path = os.path.join(UPLOAD_DIR, stored_name)

    content = await file.read()
    with open(stored_path, "wb") as f:
        f.write(content)

    return {"filename": stored_name, "original_name": file.filename or "unknown", "size": str(len(content))}
