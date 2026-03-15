"""
Session SQLAlchemy - Connexion PostgreSQL via DATABASE_URL.
Engine et session factory sont créés à la première utilisation (lazy),
pas à l'import, pour rester compatibles CI et démarrage containerisé.
"""
import os
import threading
from contextlib import contextmanager
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.models.base import Base

_engine = None
_session_factory = None
_lock = threading.Lock()


def _get_database_url() -> str:
    """
    URL de base de données depuis l'environnement.
    Si DATABASE_URL est absent (ex: CI, import check), retourne un fallback
    in-memory pour que create_engine ne plante pas à la première utilisation.
    """
    raw = os.environ.get("DATABASE_URL", "").strip()
    if not raw:
        return "sqlite:///:memory:"
    if raw.startswith("postgresql://"):
        return raw.replace("postgresql://", "postgresql+psycopg2://", 1)
    return raw


def get_engine():
    """Retourne l'engine SQLAlchemy, créé à la première utilisation."""
    global _engine
    if _engine is None:
        with _lock:
            if _engine is None:
                url = _get_database_url()
                _engine = create_engine(
                    url,
                    pool_pre_ping=True,
                    echo=False,
                )
    return _engine


def get_session_factory():
    """Retourne le sessionmaker, créé à la première utilisation (bind sur l'engine)."""
    global _session_factory
    if _session_factory is None:
        # Obtenir l'engine hors du lock pour éviter deadlock (get_engine() prend le même lock)
        engine = get_engine()
        with _lock:
            if _session_factory is None:
                _session_factory = sessionmaker(
                    autocommit=False,
                    autoflush=False,
                    bind=engine,
                )
    return _session_factory


def SessionLocal() -> Session:
    """
    Crée une nouvelle session DB (compatibilité avec scripts et get_db).
    L'engine et le sessionmaker sont initialisés au premier appel.
    """
    return get_session_factory()()


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency: DB session pour la durée de la requête."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
