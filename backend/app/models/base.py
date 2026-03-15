"""
Déclaration de la base SQLAlchemy pour les modèles.
"""
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base shared by all models."""

    pass
