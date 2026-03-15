"""
LLM observability service (lot10) - Record messages and completions per span.
Lot11: applies capture policy (metrics_only / redacted_content / full_content).
"""
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.llm_message import LLMMessage
from app.models.llm_completion import LLMCompletion
from app.models.span import Span
from app.models.trace import Trace
from app.core.services.project_service import get_capture_mode
from app.core.utils.redact import redact_text, redact_dict_strings

NOT_STORED_PLACEHOLDER = "[NOT_STORED]"


def _now() -> datetime:
    return datetime.now(timezone.utc)


def span_belongs_to_tenant(db: Session, span_id: str, org_id: str, project_id: str) -> bool:
    """Verify the span exists and belongs to the tenant (org/project)."""
    span = db.query(Span).filter(Span.span_id == span_id).first()
    if not span:
        return False
    trace = db.query(Trace).filter(
        Trace.trace_id == span.trace_id,
        Trace.org_id == org_id,
        Trace.project_id == project_id,
    ).first()
    return trace is not None


def _apply_content_policy(content: str, mode: str) -> str:
    if mode == "metrics_only":
        return NOT_STORED_PLACEHOLDER
    if mode == "redacted_content":
        return redact_text(content)
    return content


def _apply_tool_args_policy(tool_arguments: dict | None, mode: str) -> dict | None:
    if tool_arguments is None:
        return None
    if mode == "metrics_only":
        return None
    if mode == "redacted_content":
        return redact_dict_strings(tool_arguments)
    return tool_arguments


def log_llm_call(
    db: Session,
    span_id: str,
    org_id: str,
    project_id: str,
    messages: list[dict],
    completion: dict,
) -> None:
    """
    Record an LLM call for a span: insert messages then completion.
    Verifies span belongs to tenant. Raises ValueError if span invalid.
    Lot11: applies project capture_mode policy (metrics_only / redacted_content / full_content).
    """
    if not span_belongs_to_tenant(db, span_id, org_id, project_id):
        raise ValueError("Span not found or does not belong to tenant")
    mode = get_capture_mode(db, org_id, project_id)
    now = _now()
    for m in messages:
        content = _apply_content_policy(m.get("content", "") or "", mode)
        tool_args = _apply_tool_args_policy(m.get("tool_arguments"), mode)
        msg = LLMMessage(
            span_id=span_id,
            role=m.get("role", "user"),
            content=content,
            tool_name=m.get("tool_name"),
            tool_arguments=tool_args,
            created_at=now,
        )
        db.add(msg)
    response = _apply_content_policy(completion.get("response", "") or "", mode)
    comp = LLMCompletion(
        span_id=span_id,
        model=completion.get("model", ""),
        prompt_tokens=completion.get("prompt_tokens"),
        completion_tokens=completion.get("completion_tokens"),
        total_tokens=completion.get("total_tokens"),
        response=response,
        finish_reason=completion.get("finish_reason"),
        created_at=now,
    )
    db.add(comp)
    db.commit()


def get_llm_call_for_span(db: Session, span_id: str, org_id: str, project_id: str) -> tuple[list, dict | None]:
    """
    Return (messages, completion) for a span if tenant is allowed.
    Returns ([], None) if span unknown or not the tenant.
    """
    if not span_belongs_to_tenant(db, span_id, org_id, project_id):
        return [], None
    messages = (
        db.query(LLMMessage)
        .filter(LLMMessage.span_id == span_id)
        .order_by(LLMMessage.created_at)
        .all()
    )
    comp = db.query(LLMCompletion).filter(LLMCompletion.span_id == span_id).first()
    return messages, comp
