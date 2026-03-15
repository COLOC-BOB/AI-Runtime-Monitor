"""
Admin protection (lot12) - Shared key MVP.
Assumption: X-Admin-Key must equal ADMIN_API_KEY (env).
Reserve for a trusted environment (e.g. self-hosted). No user auth.
"""
import os
from typing import Annotated

from fastapi import Header, HTTPException, status


def require_admin_key(
    x_admin_key: Annotated[str | None, Header(alias="X-Admin-Key")] = None,
) -> None:
    """
    Dependency: requires X-Admin-Key to equal ADMIN_API_KEY.
    If ADMIN_API_KEY is not set, admin routes return 503 (not configured).
    """
    secret = os.environ.get("ADMIN_API_KEY", "").strip()
    if not secret:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Admin API not configured (ADMIN_API_KEY not set).",
        )
    if not x_admin_key or x_admin_key.strip() != secret:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing X-Admin-Key.",
        )
