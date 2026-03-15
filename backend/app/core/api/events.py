"""
POST /events route - LLM event ingestion (lot1).
Lot5: X-API-Key required. Lot8: tenant resolution from key (org_id/project_id not spoofable).
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.api.auth_ingest import get_ingest_tenant
from app.db.session import get_db
from app.schemas.events import EventCreate, EventResponse
from app.core.services.api_key_service import TenantContext
from app.core.services.event_service import event_service

router = APIRouter(prefix="/events", tags=["events"])


@router.post("", response_model=EventResponse)
def post_events(
    payload: EventCreate,
    db: Session = Depends(get_db),
    tenant: TenantContext = Depends(get_ingest_tenant),
) -> EventResponse:
    """
    Receive an LLM event, validate payload, persist to DB.
    If key is multi-tenant (api_keys table), org_id and project_id are
    enforced by the key; payload is ignored for those fields (anti-spoofing).
    """
    if tenant.legacy:
        org_id, project_id = payload.org_id, payload.project_id
    else:
        org_id, project_id = tenant.org_id, tenant.project_id
    event_service(db, payload, org_id=org_id, project_id=project_id)
    return EventResponse(status="accepted")
