"""
Modèle llm_completions (lot10) - Réponse du modèle rattachée à un span.
"""
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class LLMCompletion(Base):
    """Table llm_completions: one model response per span (1:1 with a span for one LLM call)."""

    __tablename__ = "llm_completions"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    span_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("spans.span_id", ondelete="CASCADE"), nullable=False, index=True
    )
    model: Mapped[str] = mapped_column(String(128), nullable=False)
    prompt_tokens: Mapped[int | None] = mapped_column(Integer, nullable=True)
    completion_tokens: Mapped[int | None] = mapped_column(Integer, nullable=True)
    total_tokens: Mapped[int | None] = mapped_column(Integer, nullable=True)
    response: Mapped[str] = mapped_column(Text, nullable=False)
    finish_reason: Mapped[str | None] = mapped_column(String(32), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
