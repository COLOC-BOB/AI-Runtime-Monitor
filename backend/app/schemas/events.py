"""
Pydantic schemas for LLM events (POST /events).
Lot6: normalized status (success | error | timeout | cancelled), optional error_type.
"""
from datetime import datetime
from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, Field

# Allowed statuses (controlled list)
EventStatusLiteral = Literal["success", "error", "timeout", "cancelled"]
# Optional error types for analytics
ErrorTypeLiteral = Literal["rate_limit", "auth_error", "provider_error", "network_error", "timeout", "unknown"]


class EventCreate(BaseModel):
    """Input payload for POST /events. Normalized status, optional error_type."""

    schema_version: str = Field(..., min_length=1, max_length=20)
    timestamp: datetime
    org_id: str = Field(..., min_length=1, max_length=255)
    project_id: str = Field(..., min_length=1, max_length=255)
    environment: str | None = Field(None, max_length=64)
    app: str | None = Field(None, max_length=255)
    agent: str | None = Field(None, max_length=255)
    task_id: str | None = Field(None, max_length=255)
    provider: str = Field(..., min_length=1, max_length=64)
    model: str = Field(..., min_length=1, max_length=255)
    operation: str = Field(..., min_length=1, max_length=64)
    tokens_in: int | None = Field(None, ge=0)
    tokens_out: int | None = Field(None, ge=0)
    duration_ms: int | None = Field(None, ge=0)
    status: EventStatusLiteral = Field(..., description="success | error | timeout | cancelled")
    cost_estimated: Decimal | None = Field(None, ge=0)
    error_code: str | None = Field(None, max_length=64)
    error_type: ErrorTypeLiteral | None = Field(
        None,
        description="rate_limit | auth_error | provider_error | network_error | timeout | unknown",
    )
    metadata: dict[str, Any] | None = None
    trace_id: str | None = Field(None, max_length=64, description="Lot9: optional link to a trace")
    span_id: str | None = Field(None, max_length=64, description="Lot9: optional link to a span")


class EventResponse(BaseModel):
    """Response for POST /events."""

    status: str = "accepted"
