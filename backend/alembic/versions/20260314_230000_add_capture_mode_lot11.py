"""add capture_mode to projects (lot11 privacy)

Revision ID: 20260314_230000
Revises: 20260314_220000
Create Date: 2026-03-14 23:00:00

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "20260314_230000"
down_revision: Union[str, None] = "20260314_220000"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "projects",
        sa.Column("capture_mode", sa.String(length=32), nullable=False, server_default="full_content"),
    )


def downgrade() -> None:
    op.drop_column("projects", "capture_mode")
