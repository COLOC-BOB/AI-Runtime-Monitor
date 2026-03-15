"""add traces, spans; add trace_id/span_id to llm_events (lot9)

Revision ID: 20260314_210000
Revises: 20260314_200000
Create Date: 2026-03-14 21:00:00

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "20260314_210000"
down_revision: Union[str, None] = "20260314_200000"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "traces",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("trace_id", sa.String(length=64), nullable=False),
        sa.Column("org_id", sa.String(length=255), nullable=False),
        sa.Column("project_id", sa.String(length=255), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("ended_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_traces_trace_id"), "traces", ["trace_id"], unique=True)
    op.create_index(op.f("ix_traces_org_id"), "traces", ["org_id"], unique=False)
    op.create_index(op.f("ix_traces_project_id"), "traces", ["project_id"], unique=False)
    op.create_index(op.f("ix_traces_started_at"), "traces", ["started_at"], unique=False)

    op.create_table(
        "spans",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("span_id", sa.String(length=64), nullable=False),
        sa.Column("trace_id", sa.String(length=64), nullable=False),
        sa.Column("parent_span_id", sa.String(length=64), nullable=True),
        sa.Column("type", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=512), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("ended_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["trace_id"], ["traces.trace_id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_spans_span_id"), "spans", ["span_id"], unique=True)
    op.create_index(op.f("ix_spans_trace_id"), "spans", ["trace_id"], unique=False)
    op.create_index(op.f("ix_spans_parent_span_id"), "spans", ["parent_span_id"], unique=False)
    op.create_index(op.f("ix_spans_type"), "spans", ["type"], unique=False)
    op.create_index(op.f("ix_spans_started_at"), "spans", ["started_at"], unique=False)

    op.add_column("llm_events", sa.Column("trace_id", sa.String(length=64), nullable=True))
    op.add_column("llm_events", sa.Column("span_id", sa.String(length=64), nullable=True))
    op.create_index(op.f("ix_llm_events_trace_id"), "llm_events", ["trace_id"], unique=False)
    op.create_index(op.f("ix_llm_events_span_id"), "llm_events", ["span_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_llm_events_span_id"), table_name="llm_events")
    op.drop_index(op.f("ix_llm_events_trace_id"), table_name="llm_events")
    op.drop_column("llm_events", "span_id")
    op.drop_column("llm_events", "trace_id")
    op.drop_index(op.f("ix_spans_started_at"), table_name="spans")
    op.drop_index(op.f("ix_spans_type"), table_name="spans")
    op.drop_index(op.f("ix_spans_parent_span_id"), table_name="spans")
    op.drop_index(op.f("ix_spans_trace_id"), table_name="spans")
    op.drop_index(op.f("ix_spans_span_id"), table_name="spans")
    op.drop_table("spans")
    op.drop_index(op.f("ix_traces_started_at"), table_name="traces")
    op.drop_index(op.f("ix_traces_project_id"), table_name="traces")
    op.drop_index(op.f("ix_traces_org_id"), table_name="traces")
    op.drop_index(op.f("ix_traces_trace_id"), table_name="traces")
    op.drop_table("traces")
