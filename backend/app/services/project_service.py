"""
Project service (lot11) - Resolve project by org/project slug and capture_mode.
"""
from sqlalchemy.orm import Session

from app.models.organization import Organization
from app.models.project import Project

CAPTURE_MODES = ("metrics_only", "redacted_content", "full_content")


def get_project_by_org_slug_and_project_slug(
    db: Session, org_slug: str, project_slug: str
) -> Project | None:
    """Return the project if org_slug and project_slug match an existing project."""
    org = db.query(Organization).filter(Organization.slug == org_slug).first()
    if not org:
        return None
    return (
        db.query(Project)
        .filter(Project.organization_id == org.id, Project.slug == project_slug)
        .first()
    )


def get_capture_mode(db: Session, org_id: str, project_id: str) -> str:
    """
    Return the project capture_mode (org_id = organization.slug, project_id = project.slug).
    If project not found, returns full_content so as not to break the flow.
    """
    project = get_project_by_org_slug_and_project_slug(db, org_id, project_id)
    if not project:
        return "full_content"
    mode = getattr(project, "capture_mode", "full_content")
    return mode if mode in CAPTURE_MODES else "full_content"
