"""
Traces/spans service (lot9) - Create and read.
"""
import uuid
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.trace import Trace
from app.models.span import Span


def _now() -> datetime:
    return datetime.now(timezone.utc)


def create_trace(db: Session, org_id: str, project_id: str, name: str, metadata: dict | None = None) -> Trace:
    """Create a trace (status running)."""
    trace_id = uuid.uuid4().hex
    now = _now()
    trace = Trace(
        trace_id=trace_id,
        org_id=org_id,
        project_id=project_id,
        name=name,
        status="running",
        started_at=now,
        ended_at=None,
        metadata_=metadata,
        created_at=now,
    )
    db.add(trace)
    db.commit()
    db.refresh(trace)
    return trace


def end_trace(db: Session, trace_id: str, org_id: str, project_id: str) -> Trace | None:
    """End a trace (ended_at=now, status=completed). Returns None if not found or wrong tenant."""
    trace = db.query(Trace).filter(
        Trace.trace_id == trace_id,
        Trace.org_id == org_id,
        Trace.project_id == project_id,
    ).first()
    if not trace:
        return None
    now = _now()
    trace.ended_at = now
    trace.status = "completed"
    db.commit()
    db.refresh(trace)
    return trace


def create_span(
    db: Session,
    trace_id: str,
    org_id: str,
    project_id: str,
    type_: str,
    name: str,
    parent_span_id: str | None = None,
    metadata: dict | None = None,
) -> Span | None:
    """Create a span in the trace. Returns None if trace not found or wrong tenant."""
    trace = db.query(Trace).filter(
        Trace.trace_id == trace_id,
        Trace.org_id == org_id,
        Trace.project_id == project_id,
    ).first()
    if not trace:
        return None
    span_id = uuid.uuid4().hex
    now = _now()
    span = Span(
        span_id=span_id,
        trace_id=trace_id,
        parent_span_id=parent_span_id,
        type=type_,
        name=name,
        status="running",
        started_at=now,
        ended_at=None,
        metadata_=metadata,
        created_at=now,
    )
    db.add(span)
    db.commit()
    db.refresh(span)
    return span


def end_span(db: Session, span_id: str, org_id: str, project_id: str) -> Span | None:
    """End a span (ended_at=now, status=completed). Verifies tenant via trace."""
    span = db.query(Span).filter(Span.span_id == span_id).first()
    if not span:
        return None
    trace = db.query(Trace).filter(
        Trace.trace_id == span.trace_id,
        Trace.org_id == org_id,
        Trace.project_id == project_id,
    ).first()
    if not trace:
        return None
    now = _now()
    span.ended_at = now
    span.status = "completed"
    db.commit()
    db.refresh(span)
    return span


def get_span_counts(db: Session, trace_ids: list[str]) -> dict[str, int]:
    """Return {trace_id: count} for the given traces."""
    if not trace_ids:
        return {}
    from sqlalchemy import func as f
    rows = db.query(Span.trace_id, f.count(Span.id)).filter(
        Span.trace_id.in_(trace_ids)
    ).group_by(Span.trace_id).all()
    return {r[0]: r[1] for r in rows}


def list_traces(
    db: Session,
    org_id: str,
    project_id: str,
    limit: int = 50,
    offset: int = 0,
    from_ts: datetime | None = None,
    to_ts: datetime | None = None,
) -> tuple[list[Trace], int]:
    """List tenant traces with pagination. Returns (list, total)."""
    q = db.query(Trace).filter(Trace.org_id == org_id, Trace.project_id == project_id)
    if from_ts is not None:
        q = q.filter(Trace.started_at >= from_ts)
    if to_ts is not None:
        q = q.filter(Trace.started_at <= to_ts)
    total = q.count()
    items = q.order_by(Trace.started_at.desc()).offset(offset).limit(limit).all()
    return items, total


def get_trace_with_spans(
    db: Session,
    trace_id: str,
    org_id: str,
    project_id: str,
) -> Trace | None:
    """Get a trace and its spans (started_at order). None if not the tenant."""
    trace = db.query(Trace).filter(
        Trace.trace_id == trace_id,
        Trace.org_id == org_id,
        Trace.project_id == project_id,
    ).first()
    if not trace:
        return None
    # Load spans (already in relation, ordered by started_at in model)
    _ = trace.spans
    return trace


def get_span_by_id(db: Session, span_id: str, org_id: str, project_id: str) -> Span | None:
    """Get a span by span_id if tenant matches (via trace)."""
    span = db.query(Span).filter(Span.span_id == span_id).first()
    if not span:
        return None
    trace = db.query(Trace).filter(
        Trace.trace_id == span.trace_id,
        Trace.org_id == org_id,
        Trace.project_id == project_id,
    ).first()
    if not trace:
        return None
    return span
