"""
Universal LLM ingestion endpoint (lot13) - POST /ingest/llm.
Authentication: X-API-Key required; multi-tenant only (no legacy).
"""
from fastapi import APIRouter, Depends, HTTPException

from sqlalchemy.orm import Session

from app.core.api.auth_ingest import get_ingest_tenant
from app.db.session import get_db
from app.schemas.ingest import IngestLLMPayload, IngestLLMResponse
from app.core.services.api_key_service import TenantContext
from app.core.services.ingest_service import _ensure_multi_tenant, ingest_llm_call

router = APIRouter(prefix="/ingest", tags=["ingest"])


@router.post("/llm", response_model=IngestLLMResponse)
def post_ingest_llm(
    payload: IngestLLMPayload,
    db: Session = Depends(get_db),
    tenant: TenantContext = Depends(get_ingest_tenant),
) -> IngestLLMResponse:
    """
    Ingests a full LLM call in one request: trace (create or reuse),
    span, messages, completion, llm_event. Requires a multi-tenant API key (org/project).
    """
    try:
        org_id, project_id = _ensure_multi_tenant(tenant)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    try:
        trace_id, span_id = ingest_llm_call(db, org_id, project_id, payload)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return IngestLLMResponse(status="stored", trace_id=trace_id, span_id=span_id)
