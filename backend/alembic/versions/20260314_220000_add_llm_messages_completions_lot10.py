"""add llm_messages, llm_completions (lot10)

Revision ID: 20260314_220000
Revises: 20260314_210000
Create Date: 2026-03-14 22:00:00

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "20260314_220000"
down_revision: Union[str, None] = "20260314_210000"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "llm_messages",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("span_id", sa.String(length=64), nullable=False),
        sa.Column("role", sa.String(length=32), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("tool_name", sa.String(length=128), nullable=True),
        sa.Column("tool_arguments", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["span_id"], ["spans.span_id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_llm_messages_span_id"), "llm_messages", ["span_id"], unique=False)
    op.create_index(op.f("ix_llm_messages_created_at"), "llm_messages", ["created_at"], unique=False)

    op.create_table(
        "llm_completions",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("span_id", sa.String(length=64), nullable=False),
        sa.Column("model", sa.String(length=128), nullable=False),
        sa.Column("prompt_tokens", sa.Integer(), nullable=True),
        sa.Column("completion_tokens", sa.Integer(), nullable=True),
        sa.Column("total_tokens", sa.Integer(), nullable=True),
        sa.Column("response", sa.Text(), nullable=False),
        sa.Column("finish_reason", sa.String(length=32), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["span_id"], ["spans.span_id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_llm_completions_span_id"), "llm_completions", ["span_id"], unique=False)
    op.create_index(op.f("ix_llm_completions_created_at"), "llm_completions", ["created_at"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_llm_completions_created_at"), table_name="llm_completions")
    op.drop_index(op.f("ix_llm_completions_span_id"), table_name="llm_completions")
    op.drop_table("llm_completions")
    op.drop_index(op.f("ix_llm_messages_created_at"), table_name="llm_messages")
    op.drop_index(op.f("ix_llm_messages_span_id"), table_name="llm_messages")
    op.drop_table("llm_messages")
