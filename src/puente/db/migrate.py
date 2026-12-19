"""Programmatic Alembic, so the CLI works from an installed wheel without alembic.ini."""

from __future__ import annotations

from alembic import command
from alembic.config import Config

SCRIPT_LOCATION = "puente.db:migrations"


class MissingDatabaseURLError(RuntimeError):
    pass


def alembic_config(database_url: str) -> Config:
    cfg = Config()
    cfg.set_main_option("script_location", SCRIPT_LOCATION)
    # Passed as an attribute, not a main option: ConfigParser would treat a
    # "%" in the password as interpolation syntax.
    cfg.attributes["database_url"] = database_url
    return cfg


def upgrade(database_url: str, revision: str = "head") -> None:
    command.upgrade(alembic_config(database_url), revision)


def downgrade(database_url: str, revision: str) -> None:
    command.downgrade(alembic_config(database_url), revision)


def current(database_url: str) -> None:
    command.current(alembic_config(database_url), verbose=False)
