"""The baseline migration against a real PostgreSQL server.

Set PUENTE_TEST_ADMIN_DATABASE_URL to a disposable database to run these.
CI provides one; locally ``docker compose up -d db`` is enough.
"""

from __future__ import annotations

import os
from collections.abc import Iterator

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import DBAPIError

from puente.db import migrate

URL = os.environ.get("PUENTE_TEST_ADMIN_DATABASE_URL", "")

pytestmark = [
    pytest.mark.db,
    pytest.mark.skipif(not URL, reason="PUENTE_TEST_ADMIN_DATABASE_URL not set"),
]


@pytest.fixture
def engine() -> Iterator[Engine]:
    eng = create_engine(URL)
    migrate.downgrade(URL, "base")
    yield eng
    with eng.begin() as conn:
        conn.execute(text("DROP TABLE IF EXISTS vault.probe"))
    migrate.downgrade(URL, "base")
    eng.dispose()


def schemas(engine: Engine) -> set[str]:
    with engine.connect() as conn:
        rows = conn.execute(text("SELECT nspname FROM pg_namespace"))
        return {row[0] for row in rows}


def test_upgrade_creates_both_schemas_closed_to_public(engine: Engine) -> None:
    migrate.upgrade(URL)

    assert {"cases", "vault"} <= schemas(engine)
    with engine.connect() as conn:
        for schema in ("cases", "vault"):
            for privilege in ("USAGE", "CREATE"):
                granted = conn.execute(
                    text("SELECT has_schema_privilege('public', :s, :p)"),
                    {"s": schema, "p": privilege},
                ).scalar_one()
                assert granted is False, (schema, privilege)


def test_downgrade_removes_empty_schemas(engine: Engine) -> None:
    migrate.upgrade(URL)
    migrate.downgrade(URL, "base")
    assert {"cases", "vault"}.isdisjoint(schemas(engine))


def test_downgrade_refuses_to_drop_a_schema_that_holds_data(engine: Engine) -> None:
    migrate.upgrade(URL)
    with engine.begin() as conn:
        conn.execute(text("CREATE TABLE vault.probe (id int)"))

    with pytest.raises(DBAPIError, match="other objects depend on it"):
        migrate.downgrade(URL, "base")
    assert "vault" in schemas(engine)
