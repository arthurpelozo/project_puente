"""Alembic environment. Online mode only: migrations always run against a real server."""

from __future__ import annotations

from alembic import context
from sqlalchemy import create_engine, pool

config = context.config
database_url = config.attributes.get("database_url")
if not database_url:
    raise RuntimeError("run migrations through `puente db ...`, which supplies the URL")

if context.is_offline_mode():
    raise RuntimeError("offline (SQL script) migrations are not supported")

engine = create_engine(database_url, poolclass=pool.NullPool)
with engine.connect() as connection:
    context.configure(connection=connection, target_metadata=None)
    with context.begin_transaction():
        context.run_migrations()
engine.dispose()
