"""
Universal LLM ingestion service (lot13).
Orchestrates trace, span, messages/completion (lot10/11), llm_event (lot1).
"""
from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy.orm import Session

from app.schemas.ingest import IngestLLMPayload, IngestTraceInput, IngestSpanInput
from app.schemas.events import EventCreate
from app.core.services.api_key_service import TenantContext
from app.core.services.trace_service import (
    create_trace,
    create_span,
    end_span,
    get_trace_with_spans,
    get_span_by_id,
)
from app.core.services.llm_service import log_llm_call
from app.core.services.event_service import event_service


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _ensure_multi_tenant(tenant: TenantContext) -> tuple[str, str]:
    """Returns (org_id, project_id) or raises ValueError if legacy."""
    if tenant.legacy or not tenant.org_id or not tenant.project_id:
        raise ValueError("Ingest requires a multi-tenant API key (org/project from key).")
    return tenant.org_id, tenant.project_id


def ingest_llm_call(db: Session, org_id: str, project_id: str, payload: IngestLLMPayload) -> tuple[str, str]:
    """
    Ingests a full LLM call: trace (create or reuse), span, messages, completion, llm_event.
    Returns (trace_id, span_id).
    Raises ValueError if provided trace_id/span_id do not belong to the tenant.
    """
    trace_input: IngestTraceInput = payload.trace or IngestTraceInput()
    span_input: IngestSpanInput = payload.span or IngestSpanInput()
    llm = payload.llm

    # --- Trace ---
    if trace_input.trace_id:
        trace = get_trace_with_spans(db, trace_input.trace_id, org_id, project_id)
        if not trace:
            raise ValueError("Trace not found or does not belong to tenant")
        trace_id = trace.trace_id
    else:
        trace = create_trace(db, org_id, project_id, trace_input.name, trace_input.metadata)
        trace_id = trace.trace_id

    # --- Span ---
    if span_input.span_id:
        span = get_span_by_id(db, span_input.span_id, org_id, project_id)
        if not span:
            raise ValueError("Span not found or does not belong to tenant")
        if span.trace_id != trace_id:
            raise ValueError("Span does not belong to the given trace")
        span_id = span.span_id
    else:
        span = create_span(
            db,
            trace_id,
            org_id,
            project_id,
            span_input.type,
            span_input.name,
            span_input.parent_span_id,
            span_input.metadata,
        )
        if not span:
            raise ValueError("Trace not found")
        span_id = span.span_id

    # --- End span (full LLM call) ---
    end_span(db, span_id, org_id, project_id)

    # --- Messages + completion (lot10/11 capture_mode) ---
    messages_dict = [
        {
            "role": m.role,
            "content": m.content,
            "tool_name": m.tool_name,
            "tool_arguments": m.tool_arguments,
        }
        for m in llm.messages
    ]
    completion_dict = {
        "model": llm.model,
        "response": llm.completion.response,
        "prompt_tokens": llm.completion.prompt_tokens,
        "completion_tokens": llm.completion.completion_tokens,
        "total_tokens": llm.completion.total_tokens,
        "finish_reason": llm.completion.finish_reason,
    }
    log_llm_call(db, span_id, org_id, project_id, messages_dict, completion_dict)

    # --- llm_event for analytics ---
    now = _now()
    tokens_in = llm.tokens_in if llm.tokens_in is not None else llm.completion.prompt_tokens
    tokens_out = llm.tokens_out if llm.tokens_out is not None else llm.completion.completion_tokens
    cost = None
    if llm.cost_estimated is not None:
        cost = Decimal(str(llm.cost_estimated)) if not isinstance(llm.cost_estimated, Decimal) else llm.cost_estimated
    event_payload = EventCreate(
        schema_version="1.0",
        timestamp=now,
        org_id=org_id,
        project_id=project_id,
        provider=llm.provider,
        model=llm.model,
        operation=llm.operation,
        tokens_in=tokens_in,
        tokens_out=tokens_out,
        duration_ms=llm.duration_ms,
        status=llm.status,
        cost_estimated=cost,
        error_code=llm.error_code,
        error_type=llm.error_type,
        metadata=llm.metadata,
        trace_id=trace_id,
        span_id=span_id,
    )
    event_service(db, event_payload, org_id=org_id, project_id=project_id)

    return trace_id, span_id
