"""
Admin routes (lot12) - Organizations, projects, API keys, capture_mode.
Protected by X-Admin-Key (ADMIN_API_KEY). No RBAC or user auth.
"""
from fastapi import APIRouter, Depends, HTTPException

from sqlalchemy.orm import Session

from app.api.auth_admin import require_admin_key
from app.db.session import get_db
from app.models.organization import Organization
from app.models.project import Project
from app.models.api_key import ApiKey
from app.schemas.admin import (
    OrganizationCreate,
    OrganizationOut,
    ProjectCreate,
    ProjectOut,
    ProjectDetailOut,
    PrivacyUpdateBody,
    ApiKeyCreate,
    ApiKeyOut,
    ApiKeyCreatedOut,
)
from app.services.api_key_service import generate_api_key
from app.services.project_service import CAPTURE_MODES

router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(require_admin_key)])


# --- Organizations ---


@router.get("/organizations", response_model=list[OrganizationOut])
def list_organizations(db: Session = Depends(get_db)) -> list[OrganizationOut]:
    """List all organizations."""
    orgs = db.query(Organization).order_by(Organization.slug).all()
    return [OrganizationOut(id=o.id, slug=o.slug, created_at=o.created_at) for o in orgs]


@router.post("/organizations", response_model=OrganizationOut)
def create_organization(
    body: OrganizationCreate,
    db: Session = Depends(get_db),
) -> OrganizationOut:
    """Create an organization (unique slug)."""
    from datetime import datetime, timezone

    existing = db.query(Organization).filter(Organization.slug == body.slug).first()
    if existing:
        raise HTTPException(status_code=409, detail="Organization slug already exists")
    org = Organization(slug=body.slug.strip(), created_at=datetime.now(timezone.utc))
    db.add(org)
    db.commit()
    db.refresh(org)
    return OrganizationOut(id=org.id, slug=org.slug, created_at=org.created_at)


# --- Projects (scoped by org) ---


@router.get("/organizations/{org_slug}/projects", response_model=list[ProjectOut])
def list_projects(
    org_slug: str,
    db: Session = Depends(get_db),
) -> list[ProjectOut]:
    """List projects for an organization."""
    org = db.query(Organization).filter(Organization.slug == org_slug).first()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    projects = db.query(Project).filter(Project.organization_id == org.id).order_by(Project.slug).all()
    return [
        ProjectOut(id=p.id, slug=p.slug, capture_mode=p.capture_mode, created_at=p.created_at)
        for p in projects
    ]


@router.post("/organizations/{org_slug}/projects", response_model=ProjectOut)
def create_project(
    org_slug: str,
    body: ProjectCreate,
    db: Session = Depends(get_db),
) -> ProjectOut:
    """Create a project in the organization (unique slug within org)."""
    from datetime import datetime, timezone

    org = db.query(Organization).filter(Organization.slug == org_slug).first()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    existing = (
        db.query(Project)
        .filter(Project.organization_id == org.id, Project.slug == body.slug.strip())
        .first()
    )
    if existing:
        raise HTTPException(status_code=409, detail="Project slug already exists in this organization")
    project = Project(
        organization_id=org.id,
        slug=body.slug.strip(),
        created_at=datetime.now(timezone.utc),
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return ProjectOut(id=project.id, slug=project.slug, capture_mode=project.capture_mode, created_at=project.created_at)


@router.get("/organizations/{org_slug}/projects/{project_slug}", response_model=ProjectDetailOut)
def get_project(
    org_slug: str,
    project_slug: str,
    db: Session = Depends(get_db),
) -> ProjectDetailOut:
    """Project detail."""
    org = db.query(Organization).filter(Organization.slug == org_slug).first()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    project = (
        db.query(Project)
        .filter(Project.organization_id == org.id, Project.slug == project_slug)
        .first()
    )
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return ProjectDetailOut(
        id=project.id,
        slug=project.slug,
        organization_slug=org.slug,
        capture_mode=project.capture_mode,
        created_at=project.created_at,
    )


@router.put("/organizations/{org_slug}/projects/{project_slug}/privacy", response_model=ProjectDetailOut)
def update_project_privacy(
    org_slug: str,
    project_slug: str,
    body: PrivacyUpdateBody,
    db: Session = Depends(get_db),
) -> ProjectDetailOut:
    """Update the project capture_mode."""
    org = db.query(Organization).filter(Organization.slug == org_slug).first()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    project = (
        db.query(Project)
        .filter(Project.organization_id == org.id, Project.slug == project_slug)
        .first()
    )
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    if body.capture_mode not in CAPTURE_MODES:
        raise HTTPException(status_code=400, detail=f"capture_mode must be one of {CAPTURE_MODES}")
    project.capture_mode = body.capture_mode
    db.commit()
    db.refresh(project)
    return ProjectDetailOut(
        id=project.id,
        slug=project.slug,
        organization_slug=org.slug,
        capture_mode=project.capture_mode,
        created_at=project.created_at,
    )


# --- API Keys (scoped by org + project) ---


@router.get(
    "/organizations/{org_slug}/projects/{project_slug}/api-keys",
    response_model=list[ApiKeyOut],
)
def list_api_keys(
    org_slug: str,
    project_slug: str,
    db: Session = Depends(get_db),
) -> list[ApiKeyOut]:
    """List project API keys (without the raw key)."""
    org = db.query(Organization).filter(Organization.slug == org_slug).first()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    project = (
        db.query(Project)
        .filter(Project.organization_id == org.id, Project.slug == project_slug)
        .first()
    )
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    keys = db.query(ApiKey).filter(ApiKey.project_id == project.id).order_by(ApiKey.created_at.desc()).all()
    return [
        ApiKeyOut(id=k.id, label=k.label, key_prefix=k.key_prefix, created_at=k.created_at)
        for k in keys
    ]


@router.post(
    "/organizations/{org_slug}/projects/{project_slug}/api-keys",
    response_model=ApiKeyCreatedOut,
)
def create_api_key(
    org_slug: str,
    project_slug: str,
    body: ApiKeyCreate,
    db: Session = Depends(get_db),
) -> ApiKeyCreatedOut:
    """Create an API key for the project. The raw key is returned only once."""
    from datetime import datetime, timezone

    org = db.query(Organization).filter(Organization.slug == org_slug).first()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    project = (
        db.query(Project)
        .filter(Project.organization_id == org.id, Project.slug == project_slug)
        .first()
    )
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    raw_key, key_hash, key_prefix = generate_api_key()
    now = datetime.now(timezone.utc)
    api_key = ApiKey(
        project_id=project.id,
        key_prefix=key_prefix,
        key_hash=key_hash,
        label=body.label.strip() if body.label and body.label.strip() else None,
        created_at=now,
    )
    db.add(api_key)
    db.commit()
    db.refresh(api_key)
    return ApiKeyCreatedOut(
        id=api_key.id,
        key=raw_key,
        key_prefix=key_prefix,
        label=api_key.label,
        created_at=api_key.created_at,
    )


@router.delete(
    "/organizations/{org_slug}/projects/{project_slug}/api-keys/{key_id}",
    status_code=204,
)
def revoke_api_key(
    org_slug: str,
    project_slug: str,
    key_id: int,
    db: Session = Depends(get_db),
) -> None:
    """Revoke (delete) an API key. It can no longer be used."""
    org = db.query(Organization).filter(Organization.slug == org_slug).first()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    project = (
        db.query(Project)
        .filter(Project.organization_id == org.id, Project.slug == project_slug)
        .first()
    )
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    api_key = db.query(ApiKey).filter(ApiKey.id == key_id, ApiKey.project_id == project.id).first()
    if not api_key:
        raise HTTPException(status_code=404, detail="API key not found")
    db.delete(api_key)
    db.commit()
