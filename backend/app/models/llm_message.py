"""
Modèle llm_messages (lot10) - Messages d'une conversation LLM rattachés à un span.
"""
from datetime import datetime
from typing import Any

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


# Allowed roles
LLM_MESSAGE_ROLES = ("system", "user", "assistant", "tool")


class LLMMessage(Base):
    """Table llm_messages: one message (role, content or tool) per row, linked to a span."""

    __tablename__ = "llm_messages"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    span_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("spans.span_id", ondelete="CASCADE"), nullable=False, index=True
    )
    role: Mapped[str] = mapped_column(String(32), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    tool_name: Mapped[str | None] = mapped_column(String(128), nullable=True)
    tool_arguments: Mapped[dict[str, Any] | None] = mapped_column(JSONB, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
