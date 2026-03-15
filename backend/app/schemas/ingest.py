"""
Schemas for universal LLM ingestion (lot13) - POST /ingest/llm.
"""
from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, Field

EventStatusLiteral = Literal["success", "error", "timeout", "cancelled"]
ErrorTypeLiteral = Literal["rate_limit", "auth_error", "provider_error", "network_error", "timeout", "unknown"]


class IngestTraceInput(BaseModel):
    """Optional trace: if trace_id absent, a trace is created."""

    trace_id: str | None = Field(None, max_length=64, description="Reuse an existing trace (must belong to tenant)")
    name: str = Field("ingest_llm", min_length=1, max_length=255)
    metadata: dict[str, Any] | None = None


class IngestSpanInput(BaseModel):
    """Optional span: if span_id absent, a span is created."""

    span_id: str | None = Field(None, max_length=64, description="Reuse an existing span (must belong to tenant)")
    parent_span_id: str | None = Field(None, max_length=64)
    type: str = Field("llm_call", min_length=1, max_length=64)
    name: str = Field("chat.completion", min_length=1, max_length=512)
    metadata: dict[str, Any] | None = None


class IngestMessageInput(BaseModel):
    """A message in the LLM conversation."""

    role: str = Field(..., min_length=1, max_length=32)
    content: str = Field("", description="Text content")
    tool_name: str | None = Field(None, max_length=128)
    tool_arguments: dict[str, Any] | None = None


class IngestCompletionInput(BaseModel):
    """Model response."""

    response: str = Field("", description="Response text")
    prompt_tokens: int | None = Field(None, ge=0)
    completion_tokens: int | None = Field(None, ge=0)
    total_tokens: int | None = Field(None, ge=0)
    finish_reason: str | None = Field(None, max_length=32)


class IngestLLMInput(BaseModel):
    """LLM block: provider, model, messages, completion, metrics."""

    provider: str = Field(..., min_length=1, max_length=64)
    model: str = Field(..., min_length=1, max_length=255)
    operation: str = Field("chat.completion", min_length=1, max_length=64)
    messages: list[IngestMessageInput] = Field(..., min_length=1)
    completion: IngestCompletionInput = Field(...)
    tool_calls: list[Any] | None = Field(None, description="Optional, not stored in detail in this lot")
    tool_results: list[Any] | None = Field(None, description="Optional")
    tokens_in: int | None = Field(None, ge=0)
    tokens_out: int | None = Field(None, ge=0)
    cost_estimated: float | Decimal | None = Field(None, ge=0)
    duration_ms: int | None = Field(None, ge=0)
    status: EventStatusLiteral = Field("success", description="success | error | timeout | cancelled")
    error_code: str | None = Field(None, max_length=64)
    error_type: ErrorTypeLiteral | None = None
    metadata: dict[str, Any] | None = None


class IngestLLMPayload(BaseModel):
    """Full payload for POST /ingest/llm."""

    trace: IngestTraceInput | None = Field(default_factory=lambda: IngestTraceInput())
    span: IngestSpanInput | None = Field(default_factory=lambda: IngestSpanInput())
    llm: IngestLLMInput = Field(...)


class IngestLLMResponse(BaseModel):
    """Response for POST /ingest/llm."""

    status: str = Field("stored", description="stored | ok")
    trace_id: str = Field(...)
    span_id: str = Field(...)
