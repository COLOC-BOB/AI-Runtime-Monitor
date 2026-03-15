"""
Endpoints traces/spans (lot9) - Multi-tenant via X-API-Key.
"""
from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.api.auth_ingest import get_ingest_tenant
from app.db.session import get_db
from app.schemas.llm import LLMCallResponse, LLMCompletionResponse, LLMMessageResponse
from app.schemas.traces import (
    SpanCreate,
    SpanDetailItem,
    SpanEndResponse,
    SpanResponse,
    TraceCreate,
    TraceDetailResponse,
    TraceEndResponse,
    TraceListItem,
    TraceListResponse,
    TraceResponse,
)
from app.core.services.api_key_service import TenantContext
from app.core.services.llm_service import get_llm_call_for_span
from app.core.services.trace_service import (
    create_span,
    create_trace,
    end_span,
    end_trace,
    get_span_counts,
    get_trace_with_spans,
    list_traces,
)

router = APIRouter(prefix="/traces", tags=["traces"])


def _tenant_org_project(tenant: TenantContext) -> tuple[str, str]:
    """Return (org_id, project_id) for tenant; raises 400 if legacy (not supported for traces)."""
    if tenant.legacy or not tenant.org_id or not tenant.project_id:
        from fastapi import HTTPException
        raise HTTPException(
            status_code=400,
            detail="Traces API requires a multi-tenant API key (org/project resolved from key).",
        )
    return tenant.org_id, tenant.project_id


def _span_to_response(span) -> SpanResponse:
    duration_ms = None
    if span.ended_at and span.started_at:
        delta = span.ended_at - span.started_at
        duration_ms = int(delta.total_seconds() * 1000)
    return SpanResponse(
        span_id=span.span_id,
        trace_id=span.trace_id,
        parent_span_id=span.parent_span_id,
        type=span.type,
        name=span.name,
        status=span.status,
        started_at=span.started_at,
        ended_at=span.ended_at,
        duration_ms=duration_ms,
        metadata=span.metadata_,
        created_at=span.created_at,
    )


@router.post("", response_model=TraceResponse)
def post_traces(
    payload: TraceCreate,
    db: Session = Depends(get_db),
    tenant: TenantContext = Depends(get_ingest_tenant),
) -> TraceResponse:
    """Start a trace."""
    org_id, project_id = _tenant_org_project(tenant)
    trace = create_trace(db, org_id, project_id, payload.name, payload.metadata)
    return TraceResponse(
        trace_id=trace.trace_id,
        org_id=trace.org_id,
        project_id=trace.project_id,
        name=trace.name,
        status=trace.status,
        started_at=trace.started_at,
        ended_at=trace.ended_at,
        metadata=trace.metadata_,
        created_at=trace.created_at,
    )


@router.post("/{trace_id}/spans", response_model=SpanResponse)
def post_traces_spans(
    trace_id: str,
    payload: SpanCreate,
    db: Session = Depends(get_db),
    tenant: TenantContext = Depends(get_ingest_tenant),
) -> SpanResponse:
    """Create a span in the trace."""
    org_id, project_id = _tenant_org_project(tenant)
    span = create_span(
        db, trace_id, org_id, project_id,
        payload.type, payload.name,
        payload.parent_span_id, payload.metadata,
    )
    if not span:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Trace not found")
    return _span_to_response(span)


@router.post("/{trace_id}/end", response_model=TraceEndResponse)
def post_traces_end(
    trace_id: str,
    db: Session = Depends(get_db),
    tenant: TenantContext = Depends(get_ingest_tenant),
) -> TraceEndResponse:
    """End a trace."""
    org_id, project_id = _tenant_org_project(tenant)
    trace = end_trace(db, trace_id, org_id, project_id)
    if not trace:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Trace not found")
    return TraceEndResponse(trace_id=trace.trace_id, ended_at=trace.ended_at)


@router.get("", response_model=TraceListResponse)
def get_traces(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    from_ts: datetime | None = Query(None, alias="from"),
    to_ts: datetime | None = Query(None, alias="to"),
    db: Session = Depends(get_db),
    tenant: TenantContext = Depends(get_ingest_tenant),
) -> TraceListResponse:
    """List traces for the tenant."""
    org_id, project_id = _tenant_org_project(tenant)
    items, total = list_traces(db, org_id, project_id, limit=limit, offset=offset, from_ts=from_ts, to_ts=to_ts)
    trace_ids = [t.trace_id for t in items]
    counts = get_span_counts(db, trace_ids)
    list_items = [
        TraceListItem(
            trace_id=t.trace_id,
            name=t.name,
            status=t.status,
            started_at=t.started_at,
            ended_at=t.ended_at,
            span_count=counts.get(t.trace_id, 0),
        )
        for t in items
    ]
    return TraceListResponse(items=list_items, total=total)


def _span_to_detail_item(span, db: Session, org_id: str, project_id: str) -> SpanDetailItem:
    """SpanResponse + LLM data if present (lot10)."""
    base = _span_to_response(span)
    messages, comp = get_llm_call_for_span(db, span.span_id, org_id, project_id)
    llm = None
    if messages or comp:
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
        llm = LLMCallResponse(messages=msg_resp, completion=comp_resp)
    return SpanDetailItem(**base.model_dump(), llm=llm)


@router.get("/{trace_id}", response_model=TraceDetailResponse)
def get_trace_detail(
  trace_id: str,
  db: Session = Depends(get_db),
  tenant: TenantContext = Depends(get_ingest_tenant),
) -> TraceDetailResponse:
    """Trace detail with spans and LLM data (lot10) if present."""
    org_id, project_id = _tenant_org_project(tenant)
    trace = get_trace_with_spans(db, trace_id, org_id, project_id)
    if not trace:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Trace not found")
    return TraceDetailResponse(
        trace=TraceResponse(
            trace_id=trace.trace_id,
            org_id=trace.org_id,
            project_id=trace.project_id,
            name=trace.name,
            status=trace.status,
            started_at=trace.started_at,
            ended_at=trace.ended_at,
            metadata=trace.metadata_,
            created_at=trace.created_at,
        ),
        spans=[_span_to_detail_item(s, db, org_id, project_id) for s in trace.spans],
    )
