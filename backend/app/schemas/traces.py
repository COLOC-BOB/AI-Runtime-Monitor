"""
Pydantic schemas for traces/spans API (lot9) and detail with LLM (lot10).
"""
from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from app.schemas.llm import LLMCallResponse


# Documented span types
SPAN_TYPE_VALUES = ("llm_call", "tool_call", "chain_step", "user_input", "output")


class TraceCreate(BaseModel):
    """Payload for POST /traces."""

    name: str = Field(..., min_length=1, max_length=255)
    metadata: dict[str, Any] | None = None


class TraceResponse(BaseModel):
    """Trace create/detail response."""

    trace_id: str
    org_id: str
    project_id: str
    name: str
    status: str
    started_at: datetime
    ended_at: datetime | None
    metadata: dict[str, Any] | None
    created_at: datetime


class SpanCreate(BaseModel):
    """Payload for POST /traces/{trace_id}/spans."""

    type: str = Field(..., min_length=1, max_length=64)
    name: str = Field(..., min_length=1, max_length=512)
    parent_span_id: str | None = None
    metadata: dict[str, Any] | None = None


class SpanResponse(BaseModel):
    """A span in responses."""

    span_id: str
    trace_id: str
    parent_span_id: str | None
    type: str
    name: str
    status: str
    started_at: datetime
    ended_at: datetime | None
    duration_ms: int | None = None
    metadata: dict[str, Any] | None
    created_at: datetime


class SpanEndResponse(BaseModel):
    """Response for POST /spans/{span_id}/end."""

    span_id: str
    ended_at: datetime
    status: str = "ok"


class TraceEndResponse(BaseModel):
    """Response for POST /traces/{trace_id}/end."""

    trace_id: str
    ended_at: datetime
    status: str = "ok"


class TraceListItem(BaseModel):
    """List item for GET /traces."""

    trace_id: str
    name: str
    status: str
    started_at: datetime
    ended_at: datetime | None
    span_count: int = 0


class TraceListResponse(BaseModel):
    """Response for GET /traces."""

    items: list[TraceListItem]
    total: int


class SpanDetailItem(SpanResponse):
    """Span with optional LLM data (lot10)."""

    llm: LLMCallResponse | None = None


class TraceDetailResponse(BaseModel):
    """Response for GET /traces/{trace_id} (trace + spans, with llm if lot10)."""

    trace: TraceResponse
    spans: list[SpanDetailItem]


