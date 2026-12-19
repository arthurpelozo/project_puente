# Dependency ledger

One line per direct dependency: why it is here and which alternative was turned down. Versions are pinned in `uv.lock`; this file records reasons, not versions. Add a line in the same pull request that adds the dependency.

## Runtime

| Package | Added | Why | Rejected alternative |
|---|---|---|---|
| fastapi | Phase 0 | Web framework named in the design (section 10); typed request handling on top of Starlette | Django: its ORM, admin and auth would duplicate SQLAlchemy and Alembic and widen the attack surface |
| uvicorn | Phase 0 | ASGI server; its access log reads the client address from the scope dict, which is what lets the H3 scrub work (ADR-0002) | Gunicorn with uvicorn workers: a process manager this traffic does not need yet |
| jinja2 | Phase 0 | Server-rendered templates with autoescaping and the gettext extension | String templates in Python: no autoescaping, so every page becomes an XSS review |
| babel | Phase 0 | Extracts strings from Python and Jinja templates and reads `.po` catalogs | Stdlib `gettext` alone: cannot extract from Jinja and needs a separate `msgfmt` step |
| pydantic | Phase 0 | Domain models and validation (design section 10); already required by FastAPI | dataclasses with hand-written validation |
| pydantic-settings | Phase 0 | Typed settings from environment and `.env`, with `SecretStr` so the database password stays out of reprs and logs | Reading `os.environ` by hand: re-implements validation and secret masking |
| sqlalchemy | Phase 0 | Tables in two schemas, two roles (design section 10) | Raw psycopg everywhere: more boilerplate and no shared table definitions for Alembic |
| alembic | Phase 0 | Migrations, run by a separate container with the owner role | yoyo-migrations: smaller community, no autogenerate |
| psycopg[binary] | Phase 0 | PostgreSQL driver; the binary wheel bundles libpq, so the image needs no compiler | asyncpg: async SQLAlchemy adds complexity a small organisation would have to maintain, for traffic it will not have |
| pynacl | Phase 0 | libsodium sealed boxes for the vault (design section 10); `puente keys generate` uses it now | `cryptography`: sealed-box semantics would have to be assembled by hand from X25519, a KDF and an AEAD |
| htmx 2.0.11 (vendored, 0BSD) | Phase 0 | Progressive enhancement for pages that already work as plain forms; served from `/static`, hash recorded in `vendor.json` | A client-side framework: the intake must work without JavaScript on low-end phones |

## Development

| Package | Added | Why | Rejected alternative |
|---|---|---|---|
| pytest, pytest-cov | Phase 0 | Tests, fixtures, parametrisation, the hard-rule ledger plugin in `tests/conftest.py`, branch coverage with a 90 % floor | unittest: no fixtures or parametrisation without extra code |
| httpx2 | Phase 0 | Starlette's `TestClient` now expects it and warns when it finds `httpx`; with warnings treated as errors, that warning fails the suite | httpx: deprecated for this use by Starlette |
| ruff | Phase 0 | Lint and format in one tool, including a bandit subset | flake8 + black + isort: three tools and three configurations for one job |
| mypy | Phase 0 | Type checking, strict on all code, including tests and scripts | pyright: the pydantic plugin targets mypy |
| bandit | Phase 0 | Security lint in CI (design section 10) | Relying on ruff's `S` rules alone: they do not cover everything bandit checks |
| pip-audit | Phase 0 | Known-vulnerability audit of the locked runtime dependencies, with hashes required | safety: its vulnerability database has commercial licence terms |
| jsonschema | Phase 1 | Validates records against the JSON Schema 2020-12 files and checks the schemas themselves; `referencing` (its dependency) resolves the extension by `$id` without network access. Dev-only until the Phase 5 exporter validates what it writes | fastjsonschema: faster, but it targets drafts 04 to 07 and stops at the first error, so the tests could not show that an invalid example fails for one reason only |
| pyyaml | Phase 1 | Reads the taxonomy and mapping files with `safe_load`; Phase 2 will also use it for the synthetic fixtures | ruamel.yaml: keeps comments on round trips, which Puente does not need because it never writes YAML |
| types-jsonschema, types-pyyaml | Phase 1 | Type stubs so that strict mypy covers the code that uses those two packages | `ignore_missing_imports`: would turn every call into `Any` and hide mistakes |

## Not added yet

Named in the design, added in the phase that first uses them: hypothesis (Phase 2, property tests for tiers and suppression), argon2-cffi (Phase 2, receipt codes), pyotp (Phase 4), Pillow and pikepdf (Phase 3, metadata removal), polars and matplotlib (Phase 5), Playwright (Phase 3, end-to-end tests).
