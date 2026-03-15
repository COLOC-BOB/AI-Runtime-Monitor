"""
Alembic env - Reads DATABASE_URL from environment.
On VPS: export DATABASE_URL or use .env (postgres:5432 for Docker network access).
"""
import os
from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config
from sqlalchemy import pool
from alembic.config import Config

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# URL depuis la variable d'environnement (prioritaire)
database_url = os.environ.get("DATABASE_URL")
if database_url:
    # Alembic sometimes expects a URL without "postgresql+psycopg2"; we keep postgresql for psycopg2
    if database_url.startswith("postgresql://"):
        database_url = database_url.replace("postgresql://", "postgresql+psycopg2://", 1)
    config.set_main_option("sqlalchemy.url", database_url)

from app.models.base import Base
import app.models  # noqa: F401 — registers models in Base.metadata

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
