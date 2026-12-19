"""Database layer: SQLAlchemy tables and Alembic migrations.

Two schemas with two roles (rule H1). ``cases`` holds submissions, cases and
audit records. ``vault`` holds sealed contact data and nothing else. The role
that serves case pages cannot select from ``vault``; Phase 2 adds the roles
and the test that proves it.
"""
