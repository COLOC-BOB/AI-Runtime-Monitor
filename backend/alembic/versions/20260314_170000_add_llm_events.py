"""add llm_events table (lot1)

Revision ID: 20260314_170000
Revises:
Create Date: 2026-03-14 17:00:00

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "20260314_170000"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "llm_events",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("schema_version", sa.String(length=20), nullable=False),
        sa.Column("timestamp", sa.DateTime(timezone=True), nullable=False),
        sa.Column("org_id", sa.String(length=255), nullable=False),
        sa.Column("project_id", sa.String(length=255), nullable=False),
        sa.Column("environment", sa.String(length=64), nullable=True),
        sa.Column("app", sa.String(length=255), nullable=True),
        sa.Column("agent", sa.String(length=255), nullable=True),
        sa.Column("task_id", sa.String(length=255), nullable=True),
        sa.Column("provider", sa.String(length=64), nullable=False),
        sa.Column("model", sa.String(length=255), nullable=False),
        sa.Column("operation", sa.String(length=64), nullable=False),
        sa.Column("tokens_in", sa.Integer(), nullable=True),
        sa.Column("tokens_out", sa.Integer(), nullable=True),
        sa.Column("duration_ms", sa.Integer(), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("cost_estimated", sa.Numeric(precision=20, scale=10), nullable=True),
        sa.Column("error_code", sa.String(length=64), nullable=True),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_llm_events_timestamp"), "llm_events", ["timestamp"], unique=False)
    op.create_index(op.f("ix_llm_events_org_id"), "llm_events", ["org_id"], unique=False)
    op.create_index(op.f("ix_llm_events_project_id"), "llm_events", ["project_id"], unique=False)
    op.create_index(op.f("ix_llm_events_model"), "llm_events", ["model"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_llm_events_model"), table_name="llm_events")
    op.drop_index(op.f("ix_llm_events_project_id"), table_name="llm_events")
    op.drop_index(op.f("ix_llm_events_org_id"), table_name="llm_events")
    op.drop_index(op.f("ix_llm_events_timestamp"), table_name="llm_events")
    op.drop_table("llm_events")
