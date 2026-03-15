"""
AI Runtime Monitor - Backend FastAPI.
Open-core: community code only in the public repo.
Optional enterprise extensions via airm_enterprise.bootstrap (import-based).
Initialisation DB différée (lazy) pour compatibilité CI et démarrage containerisé.
"""
import os
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from app.core.api.analytics import router as analytics_router
from app.core.api.events import router as events_router
from app.core.api.ingest import router as ingest_router
from app.core.api.traces import router as traces_router
from app.core.api.spans import router as spans_router
from app.core.api.projects import router as projects_router
from app.extensions import load_extensions


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Lifespan FastAPI : initialisation au démarrage, nettoyage à l'arrêt.
    Aucune connexion DB ici pour ne pas bloquer le démarrage si Postgres
    n'est pas encore prêt (ordre de démarrage Docker).
    """
    yield


def create_app() -> FastAPI:
    """Factory d'application FastAPI (bonnes pratiques, testabilité, démarrage containerisé)."""
    app = FastAPI(
        title="AI Runtime Monitor",
        description="LLM Event Collector - health, POST /events, GET analytics",
        version="0.1.0",
        lifespan=lifespan,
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

    # Core (open-source) routes
    app.include_router(events_router)
    app.include_router(analytics_router)
    app.include_router(ingest_router)
    app.include_router(traces_router)
    app.include_router(spans_router)
    app.include_router(projects_router)

    @app.get("/health")
    def health():
        """Health endpoint to verify the backend is responding."""
        return {
            "status": "ok",
            "service": "ai-runtime-monitor",
            "version": "0.1.0",
        }

    @app.get("/capabilities")
    def capabilities(request: Request):
        """
        Edition and feature flags (source of truth for the frontend).
        Community by default; enriched if a private enterprise extension is loaded.
        """
        enterprise_loaded = getattr(
            request.app.state, "enterprise_extension_loaded", False
        )
        return {
            "edition": "enterprise" if enterprise_loaded else "community",
            "features": {
                "admin": enterprise_loaded,
                "sso": enterprise_loaded,
                "rbac": enterprise_loaded,
                "alerting": enterprise_loaded,
                "audit_logs": enterprise_loaded,
                "multi_org": enterprise_loaded,
                "advanced_dashboards": enterprise_loaded,
                "export": enterprise_loaded,
            },
        }

    # Optional extension (e.g. airm_enterprise); no-op if not installed
    load_extensions(app)

    return app


app = create_app()
