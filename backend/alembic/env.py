import sys
import os
from pathlib import Path
from logging.config import fileConfig
from sqlalchemy import create_engine, pool
from alembic import context

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Get database URL from environment variable or settings
database_url = os.environ.get("DATABASE_URL")
if not database_url:
    try:
        from app.config import get_settings
        database_url = get_settings().sync_database_url
    except Exception:
        database_url = os.environ.get("DATABASE_URL_SYNC", config.get_main_option("sqlalchemy.url"))

# For Neon/PostgreSQL, ensure we use the correct driver
# If using asyncpg in the app, convert to psycopg2 for Alembic sync operations
if database_url and database_url.startswith("postgresql+asyncpg://"):
    database_url = database_url.replace("postgresql+asyncpg://", "postgresql://")

from app.database import Base
from app.models import *  # noqa: F401, F403

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    context.configure(url=database_url, target_metadata=target_metadata, literal_binds=True, dialect_opts={"paramstyle": "named"})
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = create_engine(database_url, poolclass=pool.NullPool)
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
