"""
Pydantic schemas for analytics responses (lot2).
"""
from decimal import Decimal

from pydantic import BaseModel


class SummaryResponse(BaseModel):
    """Response for GET /analytics/summary."""

    total_events: int
    total_tokens_in: int
    total_tokens_out: int
    total_cost_estimated: Decimal
    avg_duration_ms: float | None
    success_count: int
    error_count: int


class ByModelRow(BaseModel):
    """Une ligne de GET /analytics/by-model."""

    model: str
    total_events: int
    total_tokens_in: int
    total_tokens_out: int
    total_cost_estimated: Decimal
    avg_duration_ms: float | None


class ByModelResponse(BaseModel):
    """Response for GET /analytics/by-model."""

    items: list[ByModelRow]


class ByProviderRow(BaseModel):
    """One row of GET /analytics/by-provider."""

    provider: str
    total_events: int
    total_tokens_in: int
    total_tokens_out: int
    total_cost_estimated: Decimal
    avg_duration_ms: float | None


class ByProviderResponse(BaseModel):
    """Response for GET /analytics/by-provider."""

    items: list[ByProviderRow]


class ByStatusRow(BaseModel):
    """One row of GET /analytics/by-status (lot6)."""

    status: str
    total_events: int
    total_tokens_in: int
    total_tokens_out: int
    total_cost_estimated: Decimal
    avg_duration_ms: float | None


class ByStatusResponse(BaseModel):
    """Response for GET /analytics/by-status."""

    items: list[ByStatusRow]


class DailyRow(BaseModel):
    """One row of GET /analytics/timeseries/daily (lot6)."""

    date: str
    total_events: int
    total_cost_estimated: Decimal
    total_tokens_in: int
    total_tokens_out: int


class TimeseriesDailyResponse(BaseModel):
    """Response for GET /analytics/timeseries/daily."""

    items: list[DailyRow]
