"""
Pydantic schemas for LLM observability (lot10) - messages and completions.
"""
from typing import Any, Literal

from pydantic import BaseModel, Field

# Allowed roles
LLM_ROLES = Literal["system", "user", "assistant", "tool"]


class LLMMessageCreate(BaseModel):
    """A message in an LLM conversation."""

    role: str = Field(..., min_length=1, max_length=32)
    content: str = Field(..., description="Contenu texte du message")
    tool_name: str | None = Field(None, max_length=128)
    tool_arguments: dict[str, Any] | None = None


class LLMCompletionCreate(BaseModel):
    """Model response for a span."""

    model: str = Field(..., min_length=1, max_length=128)
    response: str = Field(..., description="Model response text")
    prompt_tokens: int | None = Field(None, ge=0)
    completion_tokens: int | None = Field(None, ge=0)
    total_tokens: int | None = Field(None, ge=0)
    finish_reason: str | None = Field(None, max_length=32)


class LLMCallCreate(BaseModel):
    """Payload for POST /spans/{span_id}/llm: messages + completion."""

    trace_id: str | None = Field(None, max_length=64, description="Optional, for consistency")
    span_id: str | None = Field(None, max_length=64, description="Optional, redundant with URL")
    messages: list[LLMMessageCreate] = Field(..., min_length=1)
    completion: LLMCompletionCreate = Field(...)
    model: str | None = Field(None, max_length=128, description="Summary, redundant with completion.model")
    tokens: dict[str, int] | None = Field(None, description="Token summary")
    metadata: dict[str, Any] | None = None


class LLMMessageResponse(BaseModel):
    """Message (read)."""

    role: str
    content: str
    tool_name: str | None = None
    tool_arguments: dict[str, Any] | None = None
    created_at: str


class LLMCompletionResponse(BaseModel):
    """Completion (read)."""

    model: str
    response: str
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    total_tokens: int | None = None
    finish_reason: str | None = None
    created_at: str


class LLMCallResponse(BaseModel):
    """GET response: messages + completion for a span (lot10)."""

    messages: list[LLMMessageResponse]
    completion: LLMCompletionResponse | None = None
