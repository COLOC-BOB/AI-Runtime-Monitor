"""
API key resolution service (lot8): hash and tenant lookup.
Key format: airm_<32 hex> (readable prefix + secret); storage SHA-256 hash + short prefix for debug.
"""
import hashlib
import os
import secrets
from dataclasses import dataclass
from typing import Optional

from sqlalchemy.orm import Session

from app.models.api_key import ApiKey

# Prefix for generated keys (admin/debug display)
API_KEY_PREFIX = "airm_"
# Secret length in bytes (token_hex(16) -> 32 hex chars)
API_KEY_SECRET_BYTES = 16
# Prefix stored in DB for display (airm_ + first 8 chars of secret)
API_KEY_DISPLAY_PREFIX_LEN = 5 + 8


@dataclass
class TenantContext:
    """Tenant context after key validation: org_id and project_id resolved or legacy (payload)."""

    legacy: bool
    org_id: Optional[str] = None
    project_id: Optional[str] = None


def hash_api_key(key: str) -> str:
    """Return the SHA-256 (hex) hash of the key."""
    return hashlib.sha256(key.strip().encode("utf-8")).hexdigest()


def generate_api_key() -> tuple[str, str, str]:
    """
    Generate an API key: (raw_key, key_hash, key_prefix).
    raw_key = airm_<32 hex>; show to user only once.
    key_prefix = airm_ + first 8 chars of secret (for admin display).
    """
    secret_hex = secrets.token_hex(API_KEY_SECRET_BYTES)
    raw_key = f"{API_KEY_PREFIX}{secret_hex}"
    key_hash = hash_api_key(raw_key)
    key_prefix = raw_key[:API_KEY_DISPLAY_PREFIX_LEN]
    return raw_key, key_hash, key_prefix


def resolve_tenant_by_key(db: Session, raw_key: str) -> Optional[TenantContext]:
    """
    Look up key in DB (by hash) and return linked tenant (org_id, project_id).
    Returns None if key unknown.
    """
    if not raw_key or not raw_key.strip():
        return None
    key_hash = hash_api_key(raw_key)
    row = db.query(ApiKey).filter(ApiKey.key_hash == key_hash).first()
    if not row:
        return None
    project = row.project
    org = project.organization
    return TenantContext(legacy=False, org_id=org.slug, project_id=project.slug)


def require_ingest_key_or_legacy(
    db: Session,
    x_api_key: Optional[str],
) -> TenantContext:
    """
    Validate X-API-Key: either legacy key (INGEST_API_KEY) or key in DB.
    Raises HTTPException 401 if invalid.
    """
    from fastapi import HTTPException, status

    if not x_api_key or not x_api_key.strip():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="X-API-Key header required",
        )
    secret = os.environ.get("INGEST_API_KEY", "").strip()
    if secret and x_api_key.strip() == secret:
        # Legacy global key: org_id/project_id from payload
        return TenantContext(legacy=True, org_id=None, project_id=None)
    ctx = resolve_tenant_by_key(db, x_api_key)
    if ctx is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
        )
    return ctx
