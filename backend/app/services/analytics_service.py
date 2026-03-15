"""
Analytics service - SQL aggregations on llm_events (lot2 + lot6).
DB-side computation via SQLAlchemy (count, sum, avg, group by), no in-memory load.
"""
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Date, case, cast, func, select
from sqlalchemy.orm import Session

from app.models.llm_event import LLMEvent


def _base_filter(
    org_id: str,
    project_id: str | None,
    from_ts: datetime | None,
    to_ts: datetime | None,
):
    """Common criteria for analytics queries."""
    q = LLMEvent.org_id == org_id
    if project_id is not None:
        q = q & (LLMEvent.project_id == project_id)
    if from_ts is not None:
        q = q & (LLMEvent.timestamp >= from_ts)
    if to_ts is not None:
        q = q & (LLMEvent.timestamp <= to_ts)
    return q


def get_summary(
    db: Session,
    org_id: str,
    project_id: str | None = None,
    from_ts: datetime | None = None,
    to_ts: datetime | None = None,
) -> dict:
    """Global summary: total_events, total_tokens_in/out, cost, avg_duration_ms, success_count, error_count."""
    filt = _base_filter(org_id, project_id, from_ts, to_ts)
    stmt = select(
        func.count().label("total_events"),
        func.coalesce(func.sum(LLMEvent.tokens_in), 0).label("total_tokens_in"),
        func.coalesce(func.sum(LLMEvent.tokens_out), 0).label("total_tokens_out"),
        func.coalesce(func.sum(LLMEvent.cost_estimated), 0).label("total_cost_estimated"),
        func.avg(LLMEvent.duration_ms).label("avg_duration_ms"),
        func.count(case((LLMEvent.status == "success", 1))).label("success_count"),
        func.count(case((LLMEvent.status != "success", 1))).label("error_count"),
    ).where(filt)
    row = db.execute(stmt).one()
    return {
        "total_events": row.total_events or 0,
        "total_tokens_in": int(row.total_tokens_in or 0),
        "total_tokens_out": int(row.total_tokens_out or 0),
        "total_cost_estimated": row.total_cost_estimated if row.total_cost_estimated is not None else Decimal("0"),
        "avg_duration_ms": float(row.avg_duration_ms) if row.avg_duration_ms is not None else None,
        "success_count": row.success_count or 0,
        "error_count": row.error_count or 0,
    }


def get_by_status(
    db: Session,
    org_id: str,
    project_id: str | None = None,
    from_ts: datetime | None = None,
    to_ts: datetime | None = None,
) -> list[dict]:
    """Metrics grouped by status (lot6)."""
    filt = _base_filter(org_id, project_id, from_ts, to_ts)
    stmt = (
        select(
            LLMEvent.status,
            func.count().label("total_events"),
            func.coalesce(func.sum(LLMEvent.tokens_in), 0).label("total_tokens_in"),
            func.coalesce(func.sum(LLMEvent.tokens_out), 0).label("total_tokens_out"),
            func.coalesce(func.sum(LLMEvent.cost_estimated), 0).label("total_cost_estimated"),
            func.avg(LLMEvent.duration_ms).label("avg_duration_ms"),
        )
        .where(filt)
        .group_by(LLMEvent.status)
    )
    rows = db.execute(stmt).all()
    return [
        {
            "status": r.status,
            "total_events": r.total_events,
            "total_tokens_in": int(r.total_tokens_in or 0),
            "total_tokens_out": int(r.total_tokens_out or 0),
            "total_cost_estimated": r.total_cost_estimated if r.total_cost_estimated is not None else Decimal("0"),
            "avg_duration_ms": float(r.avg_duration_ms) if r.avg_duration_ms is not None else None,
        }
        for r in rows
    ]


def get_daily_timeseries(
    db: Session,
    org_id: str,
    project_id: str | None = None,
    from_ts: datetime | None = None,
    to_ts: datetime | None = None,
) -> list[dict]:
    """Daily series: date, total_events, total_cost_estimated, total_tokens_in, total_tokens_out (lot6)."""
    filt = _base_filter(org_id, project_id, from_ts, to_ts)
    date_expr = cast(LLMEvent.timestamp, Date)
    stmt = (
        select(
            date_expr.label("date"),
            func.count().label("total_events"),
            func.coalesce(func.sum(LLMEvent.cost_estimated), 0).label("total_cost_estimated"),
            func.coalesce(func.sum(LLMEvent.tokens_in), 0).label("total_tokens_in"),
            func.coalesce(func.sum(LLMEvent.tokens_out), 0).label("total_tokens_out"),
        )
        .where(filt)
        .group_by(date_expr)
        .order_by(date_expr)
    )
    rows = db.execute(stmt).all()
    return [
        {
            "date": r.date.isoformat() if hasattr(r.date, "isoformat") else str(r.date),
            "total_events": r.total_events,
            "total_cost_estimated": r.total_cost_estimated if r.total_cost_estimated is not None else Decimal("0"),
            "total_tokens_in": int(r.total_tokens_in or 0),
            "total_tokens_out": int(r.total_tokens_out or 0),
        }
        for r in rows
    ]


def get_by_model(
    db: Session,
    org_id: str,
    project_id: str | None = None,
    from_ts: datetime | None = None,
    to_ts: datetime | None = None,
) -> list[dict]:
    """Metrics grouped by model."""
    filt = _base_filter(org_id, project_id, from_ts, to_ts)
    stmt = (
        select(
            LLMEvent.model,
            func.count().label("total_events"),
            func.coalesce(func.sum(LLMEvent.tokens_in), 0).label("total_tokens_in"),
            func.coalesce(func.sum(LLMEvent.tokens_out), 0).label("total_tokens_out"),
            func.coalesce(func.sum(LLMEvent.cost_estimated), 0).label("total_cost_estimated"),
            func.avg(LLMEvent.duration_ms).label("avg_duration_ms"),
        )
        .where(filt)
        .group_by(LLMEvent.model)
    )
    rows = db.execute(stmt).all()
    return [
        {
            "model": r.model,
            "total_events": r.total_events,
            "total_tokens_in": int(r.total_tokens_in or 0),
            "total_tokens_out": int(r.total_tokens_out or 0),
            "total_cost_estimated": r.total_cost_estimated if r.total_cost_estimated is not None else Decimal("0"),
            "avg_duration_ms": float(r.avg_duration_ms) if r.avg_duration_ms is not None else None,
        }
        for r in rows
    ]


def get_by_provider(
    db: Session,
    org_id: str,
    project_id: str | None = None,
    from_ts: datetime | None = None,
    to_ts: datetime | None = None,
) -> list[dict]:
    """Metrics grouped by provider."""
    filt = _base_filter(org_id, project_id, from_ts, to_ts)
    stmt = (
        select(
            LLMEvent.provider,
            func.count().label("total_events"),
            func.coalesce(func.sum(LLMEvent.tokens_in), 0).label("total_tokens_in"),
            func.coalesce(func.sum(LLMEvent.tokens_out), 0).label("total_tokens_out"),
            func.coalesce(func.sum(LLMEvent.cost_estimated), 0).label("total_cost_estimated"),
            func.avg(LLMEvent.duration_ms).label("avg_duration_ms"),
        )
        .where(filt)
        .group_by(LLMEvent.provider)
    )
    rows = db.execute(stmt).all()
    return [
        {
            "provider": r.provider,
            "total_events": r.total_events,
            "total_tokens_in": int(r.total_tokens_in or 0),
            "total_tokens_out": int(r.total_tokens_out or 0),
            "total_cost_estimated": r.total_cost_estimated if r.total_cost_estimated is not None else Decimal("0"),
            "avg_duration_ms": float(r.avg_duration_ms) if r.avg_duration_ms is not None else None,
        }
        for r in rows
    ]
