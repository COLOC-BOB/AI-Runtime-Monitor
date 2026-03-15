"""
LLM event insert service (lot1).
"""
import logging
from datetime import datetime
from decimal import Decimal

from sqlalchemy.orm import Session

from app.models.llm_event import LLMEvent
from app.schemas.events import EventCreate

logger = logging.getLogger(__name__)


def event_service(
    db: Session,
    payload: EventCreate,
    org_id: str | None = None,
    project_id: str | None = None,
) -> LLMEvent:
    """
    Persist an event to DB and return the created instance.
    If org_id/project_id provided (lot8 multi-tenant), they override the payload.
    """
    resolved_org = org_id if org_id is not None else payload.org_id
    resolved_project = project_id if project_id is not None else payload.project_id
    event = LLMEvent(
        schema_version=payload.schema_version,
        timestamp=payload.timestamp,
        org_id=resolved_org,
        project_id=resolved_project,
        environment=payload.environment,
        app=payload.app,
        agent=payload.agent,
        task_id=payload.task_id,
        provider=payload.provider,
        model=payload.model,
        operation=payload.operation,
        tokens_in=payload.tokens_in,
        tokens_out=payload.tokens_out,
        duration_ms=payload.duration_ms,
        status=payload.status,
        cost_estimated=payload.cost_estimated,
        error_code=payload.error_code,
        error_type=payload.error_type,
        metadata_=payload.metadata,
        trace_id=payload.trace_id,
        span_id=payload.span_id,
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    logger.info(
        "event inserted provider=%s model=%s tokens_in=%s tokens_out=%s duration_ms=%s status=%s",
        payload.provider,
        payload.model,
        payload.tokens_in,
        payload.tokens_out,
        payload.duration_ms,
        payload.status,
    )
    return event
