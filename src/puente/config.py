"""Runtime settings, read from ``PUENTE_*`` environment variables or ``deploy/.env``.

The same file feeds Docker Compose, so one copy of ``deploy/.env.example``
configures both the containers and a process started from the repository root.

Each process gets only the credentials it needs. The web process has no
database owner URL at all; that one exists for migrations and the CLI.
Phase 2 adds the separate ``cases`` and ``vault`` role URLs (rule H1).
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

Environment = Literal["development", "test", "demo", "production"]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="PUENTE_",
        env_file="deploy/.env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    env: Environment = "development"

    # Spanish is the source language of every string (ADR-0001). Other
    # locales fall back to it, never to English.
    default_locale: Literal["es_CL", "pt_BR", "en"] = "es_CL"

    # SecretStr keeps the password out of reprs, tracebacks and logs.
    admin_database_url: SecretStr | None = Field(
        default=None,
        description="Schema owner connection. Migrations and CLI only.",
    )

    key_dir: Path | None = Field(
        default=None,
        description="Directory for the development vault keypair. Must be outside git.",
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
