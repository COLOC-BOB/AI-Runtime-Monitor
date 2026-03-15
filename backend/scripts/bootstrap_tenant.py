#!/usr/bin/env python3
"""
Script lot8: create an organization, a project and a test API key.
Run from backend/ with DATABASE_URL set.
Usage:
  cd backend && PYTHONPATH=. python scripts/bootstrap_tenant.py org_demo project_demo
  cd backend && PYTHONPATH=. python scripts/bootstrap_tenant.py org_demo project_demo --label "Dev key"
"""
import argparse
import os
import sys
from datetime import datetime, timezone

# Allow model imports (from host: backend/; from container: /app)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.models.api_key import ApiKey
from app.models.organization import Organization
from app.models.project import Project
from app.core.services.api_key_service import generate_api_key


def main() -> None:
    parser = argparse.ArgumentParser(description="Create org + project + API key (lot8)")
    parser.add_argument("org_id", help="Organization slug (e.g. org_demo)")
    parser.add_argument("project_id", help="Project slug (e.g. project_demo)")
    parser.add_argument("--label", default=None, help="Optional label for the key")
    args = parser.parse_args()

    if not os.environ.get("DATABASE_URL"):
        print("Error: DATABASE_URL must be set.", file=sys.stderr)
        sys.exit(1)

    db: Session = SessionLocal()
    try:
        org = db.query(Organization).filter(Organization.slug == args.org_id).first()
        if not org:
            org = Organization(slug=args.org_id, created_at=datetime.now(timezone.utc))
            db.add(org)
            db.flush()
            print(f"Organization created: {args.org_id}")
        else:
            print(f"Existing organization: {args.org_id}")

        project = (
            db.query(Project)
            .filter(Project.organization_id == org.id, Project.slug == args.project_id)
            .first()
        )
        if not project:
            project = Project(
                organization_id=org.id,
                slug=args.project_id,
                created_at=datetime.now(timezone.utc),
            )
            db.add(project)
            db.flush()
            print(f"Project created: {args.project_id}")
        else:
            print(f"Existing project: {args.project_id}")

        raw_key, key_hash, key_prefix = generate_api_key()
        api_key = ApiKey(
            project_id=project.id,
            key_prefix=key_prefix,
            key_hash=key_hash,
            label=args.label,
            created_at=datetime.now(timezone.utc),
        )
        db.add(api_key)
        db.commit()

        print()
        print("API key created (copy once, not stored in plaintext):")
        print(raw_key)
        print()
        print(f"Prefix (debug/admin): {key_prefix}")
        print("Usage: X-API-Key header with the key above.")
        print("org_id and project_id are resolved automatically from the key.")
    except Exception as e:
        db.rollback()
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    main()
