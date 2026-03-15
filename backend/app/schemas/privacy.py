"""
Privacy policy API schemas (lot11).
"""
from typing import Literal

from pydantic import BaseModel, Field

CaptureMode = Literal["metrics_only", "redacted_content", "full_content"]


class PrivacyResponse(BaseModel):
    """Response for GET /projects/{project_id}/privacy."""

    capture_mode: CaptureMode = Field(..., description="Project capture mode")


class PrivacyUpdate(BaseModel):
    """Body for PUT /projects/{project_id}/privacy."""

    capture_mode: CaptureMode = Field(..., description="New capture mode")
