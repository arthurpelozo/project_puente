"""``puente.core`` stays pure: no I/O, no frameworks, no imports from other Puente packages.

Domain rules (tiers, consent, suppression) are the part of Puente that must be
easiest to read, test and audit. Keeping them free of I/O means a reviewer can
check them without a database, and property tests can run thousands of cases
in seconds.
"""

from __future__ import annotations

import ast
from pathlib import Path

ALLOWED_STDLIB = frozenset(
    {
        "__future__",
        "abc",
        "collections",
        "dataclasses",
        "datetime",
        "decimal",
        "enum",
        "fractions",
        "functools",
        "hashlib",
        "itertools",
        "json",
        "math",
        "numbers",
        "operator",
        "re",
        "statistics",
        "string",
        "types",
        "typing",
        "uuid",
    }
)
ALLOWED_THIRD_PARTY = frozenset({"annotated_types", "pydantic", "typing_extensions"})


def _top(module: str) -> str:
    return module.split(".", 1)[0]


def core_import_violations(core_dir: Path) -> tuple[list[str], int]:
    """Return (violations, number of files scanned)."""
    violations: list[str] = []
    files = sorted(core_dir.rglob("*.py"))
    for path in files:
        depth = len(path.relative_to(core_dir).parts) - 1  # package levels below core
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                modules = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom):
                if node.level:
                    if node.level - 1 > depth:  # climbs out of puente.core
                        violations.append(f"{path.name}:{node.lineno} relative import leaves core")
                    continue
                modules = [node.module or ""]
            else:
                continue
            for module in modules:
                allowed = (
                    module == "puente.core"
                    or module.startswith("puente.core.")
                    or _top(module) in ALLOWED_STDLIB
                    or _top(module) in ALLOWED_THIRD_PARTY
                )
                if not allowed:
                    violations.append(f"{path.name}:{node.lineno} imports {module}")
    return violations, len(files)


def test_core_imports_only_pure_modules(repo_root: Path) -> None:
    violations, scanned = core_import_violations(repo_root / "src" / "puente" / "core")
    assert scanned >= 1
    assert violations == []


def test_checker_flags_io_frameworks_and_outer_layers(tmp_path: Path) -> None:
    core = tmp_path / "core"
    (core / "sub").mkdir(parents=True)
    (core / "__init__.py").write_text("from .sub import thing\n")
    (core / "bad.py").write_text(
        "import os\n"
        "import sqlalchemy\n"
        "from pathlib import Path\n"
        "from puente.db import tables\n"
        "from puente.core.tiers import Tier\n"
        "from typing import Final\n"
    )
    (core / "sub" / "deep.py").write_text("from .. import ok\nfrom ... import web\n")

    violations, _ = core_import_violations(core)

    flagged = sorted(v.split(" ", 1)[1] for v in violations)
    assert flagged == [
        "imports os",
        "imports pathlib",
        "imports puente.db",
        "imports sqlalchemy",
        "relative import leaves core",
    ]
