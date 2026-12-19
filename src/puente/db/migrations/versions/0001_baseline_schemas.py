"""Create the two schemas that keep identity apart from case content (rule H1).

Revision ID: 0001
Revises:
Create Date: 2026-12-19

Tables and the per-schema roles arrive in Phase 2. New schemas grant nothing
to PUBLIC by default; the REVOKE statements make that intent explicit and
keep it true if a later PostgreSQL default changes.

Downgrade uses plain DROP SCHEMA (RESTRICT): it refuses to run while either
schema still holds objects, so it can never delete case or vault data.
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

SCHEMAS = ("cases", "vault")


def upgrade() -> None:
    for schema in SCHEMAS:
        op.execute(f"CREATE SCHEMA IF NOT EXISTS {schema}")
        op.execute(f"REVOKE ALL ON SCHEMA {schema} FROM PUBLIC")
    op.execute("COMMENT ON SCHEMA cases IS 'Submissions, cases, tiers, audit. No identity data.'")
    op.execute("COMMENT ON SCHEMA vault IS 'Sealed contact records only. Rule H1.'")


def downgrade() -> None:
    for schema in reversed(SCHEMAS):
        op.execute(f"DROP SCHEMA {schema}")
