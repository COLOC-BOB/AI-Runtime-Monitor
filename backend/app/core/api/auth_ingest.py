"""
Ingestion protection (lot5 + lot8): X-API-Key required.
Lot8: tenant resolution by key (api_keys table) or legacy key (INGEST_API_KEY).
"""
from typing import Annotated

from fastapi import Depends, Header
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.services.api_key_service import TenantContext, require_ingest_key_or_legacy


def get_ingest_tenant(
    x_api_key: Annotated[str | None, Header(alias="X-API-Key")] = None,
    db: Session = Depends(get_db),
) -> TenantContext:
    """
    Dependency: validates X-API-Key (legacy or api_keys table) and returns tenant context.
    In multi-tenant mode (key in DB), org_id and project_id are resolved from the key.
    """
    return require_ingest_key_or_legacy(db, x_api_key)
