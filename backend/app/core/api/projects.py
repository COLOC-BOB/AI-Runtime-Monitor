"""
Project endpoints (lot11): privacy policy (capture_mode).
GET/PUT /projects/{project_id}/privacy; multi-tenant via X-API-Key.
"""
from fastapi import APIRouter, Depends, HTTPException

from app.core.api.auth_ingest import get_ingest_tenant
from app.db.session import get_db
from app.schemas.privacy import PrivacyResponse, PrivacyUpdate
from app.core.services.api_key_service import TenantContext
from app.core.services.project_service import (
    get_project_by_org_slug_and_project_slug,
    CAPTURE_MODES,
)
from sqlalchemy.orm import Session

router = APIRouter(prefix="/projects", tags=["projects"])


def _ensure_tenant_and_match_project(tenant: TenantContext, project_id: str) -> None:
    """Requires multi-tenant key and that path project_id matches tenant."""
    if tenant.legacy or not tenant.org_id or not tenant.project_id:
        raise HTTPException(
            status_code=400,
            detail="Privacy API requires a multi-tenant API key.",
        )
    if tenant.project_id != project_id:
        raise HTTPException(status_code=403, detail="Project does not match API key scope.")


@router.get("/{project_id}/privacy", response_model=PrivacyResponse)
def get_project_privacy(
    project_id: str,
    db: Session = Depends(get_db),
    tenant: TenantContext = Depends(get_ingest_tenant),
) -> PrivacyResponse:
    """Returns the project privacy policy (capture_mode)."""
    _ensure_tenant_and_match_project(tenant, project_id)
    project = get_project_by_org_slug_and_project_slug(db, tenant.org_id, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    mode = getattr(project, "capture_mode", "full_content")
    if mode not in CAPTURE_MODES:
        mode = "full_content"
    return PrivacyResponse(capture_mode=mode)


@router.put("/{project_id}/privacy", response_model=PrivacyResponse)
def put_project_privacy(
    project_id: str,
    payload: PrivacyUpdate,
    db: Session = Depends(get_db),
    tenant: TenantContext = Depends(get_ingest_tenant),
) -> PrivacyResponse:
    """Updates the project privacy policy (capture_mode)."""
    _ensure_tenant_and_match_project(tenant, project_id)
    project = get_project_by_org_slug_and_project_slug(db, tenant.org_id, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    project.capture_mode = payload.capture_mode
    db.commit()
    db.refresh(project)
    return PrivacyResponse(capture_mode=project.capture_mode)
