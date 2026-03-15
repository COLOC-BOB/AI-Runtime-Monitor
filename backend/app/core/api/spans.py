"""
Endpoints spans (lot9): end; lot10: log_llm_call.
"""
from fastapi import APIRouter, Depends, HTTPException

from app.core.api.auth_ingest import get_ingest_tenant
from app.db.session import get_db
from app.schemas.llm import LLMCallCreate, LLMCallResponse
from app.schemas.traces import SpanEndResponse
from app.core.services.api_key_service import TenantContext
from app.core.services.trace_service import end_span
from app.core.services.llm_service import log_llm_call, get_llm_call_for_span
from sqlalchemy.orm import Session

router = APIRouter(prefix="/spans", tags=["spans"])


def _tenant_org_project(tenant: TenantContext) -> tuple[str, str]:
    if tenant.legacy or not tenant.org_id or not tenant.project_id:
        raise HTTPException(
            status_code=400,
            detail="Spans API requires a multi-tenant API key.",
        )
    return tenant.org_id, tenant.project_id


@router.post("/{span_id}/end", response_model=SpanEndResponse)
def post_spans_end(
    span_id: str,
    db: Session = Depends(get_db),
    tenant: TenantContext = Depends(get_ingest_tenant),
) -> SpanEndResponse:
    """End a span."""
    org_id, project_id = _tenant_org_project(tenant)
    span = end_span(db, span_id, org_id, project_id)
    if not span:
        raise HTTPException(status_code=404, detail="Span not found")
    return SpanEndResponse(span_id=span.span_id, ended_at=span.ended_at)


@router.post("/{span_id}/llm")
def post_spans_llm(
    span_id: str,
    payload: LLMCallCreate,
    db: Session = Depends(get_db),
    tenant: TenantContext = Depends(get_ingest_tenant),
):
    """Record LLM messages and completion for a span (lot10)."""
    org_id, project_id = _tenant_org_project(tenant)
    messages = [m.model_dump() for m in payload.messages]
    completion = payload.completion.model_dump()
    try:
        log_llm_call(db, span_id, org_id, project_id, messages, completion)
    except ValueError:
        raise HTTPException(status_code=404, detail="Span not found or does not belong to tenant")
    return {"status": "ok", "span_id": span_id}


@router.get("/{span_id}/llm", response_model=LLMCallResponse)
def get_spans_llm(
    span_id: str,
    db: Session = Depends(get_db),
    tenant: TenantContext = Depends(get_ingest_tenant),
) -> LLMCallResponse:
    """Return messages and completion for a span (lot10)."""
    org_id, project_id = _tenant_org_project(tenant)
    messages, comp = get_llm_call_for_span(db, span_id, org_id, project_id)
    if not messages and comp is None:
        raise HTTPException(status_code=404, detail="Span not found or no LLM data")
    from app.schemas.llm import LLMMessageResponse, LLMCompletionResponse
    msg_resp = [
        LLMMessageResponse(
            role=m.role,
            content=m.content,
            tool_name=m.tool_name,
            tool_arguments=m.tool_arguments,
            created_at=m.created_at.isoformat(),
        )
        for m in messages
    ]
    comp_resp = None
    if comp:
        comp_resp = LLMCompletionResponse(
            model=comp.model,
            response=comp.response,
            prompt_tokens=comp.prompt_tokens,
            completion_tokens=comp.completion_tokens,
            total_tokens=comp.total_tokens,
            finish_reason=comp.finish_reason,
            created_at=comp.created_at.isoformat(),
        )
    return LLMCallResponse(messages=msg_resp, completion=comp_resp)
