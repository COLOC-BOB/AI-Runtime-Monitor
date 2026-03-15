"""
GET analytics endpoints - Summaries and metrics by model/provider (lot2).
"""
from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.analytics import (
    ByModelResponse,
    ByModelRow,
    ByProviderResponse,
    ByProviderRow,
    ByStatusResponse,
    ByStatusRow,
    DailyRow,
    SummaryResponse,
    TimeseriesDailyResponse,
)
from app.core.services.analytics_service import (
    get_by_model,
    get_by_provider,
    get_by_status,
    get_daily_timeseries,
    get_summary,
)

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/summary", response_model=SummaryResponse)
def analytics_summary(
    org_id: str = Query(..., min_length=1, description="Organization identifier (required)"),
    project_id: str | None = Query(None, description="Filter by project"),
    from_ts: datetime | None = Query(None, alias="from", description="Range start (timestamp)"),
    to_ts: datetime | None = Query(None, alias="to", description="Range end (timestamp)"),
    db: Session = Depends(get_db),
) -> SummaryResponse:
    """Global summary: total_events, tokens, cost, avg duration, success/error."""
    data = get_summary(db, org_id=org_id, project_id=project_id, from_ts=from_ts, to_ts=to_ts)
    return SummaryResponse(**data)


@router.get("/by-model", response_model=ByModelResponse)
def analytics_by_model(
    org_id: str = Query(..., min_length=1, description="Organization identifier (required)"),
    project_id: str | None = Query(None, description="Filter by project"),
    from_ts: datetime | None = Query(None, alias="from", description="Range start (timestamp)"),
    to_ts: datetime | None = Query(None, alias="to", description="Range end (timestamp)"),
    db: Session = Depends(get_db),
) -> ByModelResponse:
    """Aggregated metrics by model."""
    rows = get_by_model(db, org_id=org_id, project_id=project_id, from_ts=from_ts, to_ts=to_ts)
    return ByModelResponse(items=[ByModelRow(**r) for r in rows])


@router.get("/by-provider", response_model=ByProviderResponse)
def analytics_by_provider(
    org_id: str = Query(..., min_length=1, description="Organization identifier (required)"),
    project_id: str | None = Query(None, description="Filter by project"),
    from_ts: datetime | None = Query(None, alias="from", description="Range start (timestamp)"),
    to_ts: datetime | None = Query(None, alias="to", description="Range end (timestamp)"),
    db: Session = Depends(get_db),
) -> ByProviderResponse:
    """Aggregated metrics by provider."""
    rows = get_by_provider(db, org_id=org_id, project_id=project_id, from_ts=from_ts, to_ts=to_ts)
    return ByProviderResponse(items=[ByProviderRow(**r) for r in rows])


@router.get("/by-status", response_model=ByStatusResponse)
def analytics_by_status(
    org_id: str = Query(..., min_length=1, description="Organization identifier (required)"),
    project_id: str | None = Query(None, description="Filter by project"),
    from_ts: datetime | None = Query(None, alias="from", description="Range start (timestamp)"),
    to_ts: datetime | None = Query(None, alias="to", description="Range end (timestamp)"),
    db: Session = Depends(get_db),
) -> ByStatusResponse:
    """Breakdown by status (success, error, timeout, cancelled) — lot6."""
    rows = get_by_status(db, org_id=org_id, project_id=project_id, from_ts=from_ts, to_ts=to_ts)
    return ByStatusResponse(items=[ByStatusRow(**r) for r in rows])


@router.get("/timeseries/daily", response_model=TimeseriesDailyResponse)
def analytics_timeseries_daily(
    org_id: str = Query(..., min_length=1, description="Organization identifier (required)"),
    project_id: str | None = Query(None, description="Filter by project"),
    from_ts: datetime | None = Query(None, alias="from", description="Range start (timestamp)"),
    to_ts: datetime | None = Query(None, alias="to", description="Range end (timestamp)"),
    db: Session = Depends(get_db),
) -> TimeseriesDailyResponse:
    """Daily series: events, cost, tokens per day — lot6."""
    rows = get_daily_timeseries(db, org_id=org_id, project_id=project_id, from_ts=from_ts, to_ts=to_ts)
    return TimeseriesDailyResponse(items=[DailyRow(**r) for r in rows])
