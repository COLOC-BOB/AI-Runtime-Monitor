"""
Modèle Project (lot8) - Un projet appartient à une organisation.
"""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Project(Base):
    """Table projects: one project per application, linked to an organization."""

    __tablename__ = "projects"
    __table_args__ = (UniqueConstraint("organization_id", "slug", name="uq_project_org_slug"),)

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    organization_id: Mapped[int] = mapped_column(ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    slug: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    # Lot11 : politique de capture (metrics_only | redacted_content | full_content)
    capture_mode: Mapped[str] = mapped_column(String(32), nullable=False, default="full_content")

    organization: Mapped["Organization"] = relationship("Organization", back_populates="projects")
    api_keys: Mapped[list["ApiKey"]] = relationship("ApiKey", back_populates="project")
