"""
AI Runtime Monitor - Backend FastAPI.
Lot0 : /health. Lot1 : POST /events. Lot5 : CORS configurable, X-API-Key ingestion.
"""
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.analytics import router as analytics_router
from app.api.events import router as events_router
from app.api.ingest import router as ingest_router
from app.api.traces import router as traces_router
from app.api.spans import router as spans_router
from app.api.projects import router as projects_router
from app.api.admin import router as admin_router

app = FastAPI(
    title="AI Runtime Monitor",
    description="LLM Event Collector - health, POST /events, GET analytics",
    version="0.1.0",
)

_cors_origins = os.environ.get("CORS_ORIGINS", "*").strip()
origins = [o.strip() for o in _cors_origins.split(",") if o.strip()] if _cors_origins else ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(events_router)
app.include_router(analytics_router)
app.include_router(ingest_router)
app.include_router(traces_router)
app.include_router(spans_router)
app.include_router(projects_router)
app.include_router(admin_router)


@app.get("/health")
def health():
    """Health endpoint to verify the backend is responding."""
    return {
        "status": "ok",
        "service": "ai-runtime-monitor",
        "version": "0.1.0",
    }
