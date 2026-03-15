"""
Admin API schemas (lot12) - Organizations, projects, API keys.
"""
from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.privacy import CaptureMode


class OrganizationCreate(BaseModel):
    """Organization creation."""

    slug: str = Field(..., min_length=1, max_length=255, description="Unique identifier (slug)")


class OrganizationOut(BaseModel):
    """Organization (read)."""

    id: int
    slug: str
    created_at: datetime


class ProjectCreate(BaseModel):
    """Project creation."""

    slug: str = Field(..., min_length=1, max_length=255, description="Unique identifier within org")


class ProjectOut(BaseModel):
    """Project in list."""

    id: int
    slug: str
    capture_mode: str
    created_at: datetime


class ProjectDetailOut(BaseModel):
    """Project detail (for project page)."""

    id: int
    slug: str
    organization_slug: str
    capture_mode: str
    created_at: datetime


class PrivacyUpdateBody(BaseModel):
    """Body for capture_mode update (admin)."""

    capture_mode: CaptureMode


class ApiKeyCreate(BaseModel):
    """API key creation (optional label)."""

    label: str | None = Field(None, max_length=255)


class ApiKeyOut(BaseModel):
    """API key in list (raw key never returned)."""

    id: int
    label: str | None
    key_prefix: str
    created_at: datetime


class ApiKeyCreatedOut(BaseModel):
    """API key creation response: raw key returned only once."""

    id: int
    key: str = Field(..., description="Raw key — copy and store securely, not shown again")
    key_prefix: str
    label: str | None
    created_at: datetime
