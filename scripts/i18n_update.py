"""Re-extract UI strings and merge them into every catalog.

Usage: uv run python scripts/i18n_update.py

Wraps ``pybabel extract`` and ``pybabel update`` with the flags this project
uses, so catalogs stay diff-friendly (no line wrapping, file-level locations).
Run it after adding or changing any ``_()`` string, then translate the new
entries in ``en`` (and ``pt_BR`` when that work starts).
"""

from __future__ import annotations

# pybabel runs with a fixed argv and no shell.
import subprocess  # nosec B404
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
I18N = ROOT / "src" / "puente" / "web" / "i18n"
POT = I18N / "messages.pot"


def main() -> int:
    pybabel = [sys.executable, "-m", "babel.messages.frontend"]
    extract = [
        *pybabel,
        "extract",
        "-F",
        str(ROOT / "scripts" / "babel.cfg"),
        "--no-wrap",
        "--add-location=file",
        "--sort-by-file",
        "--project=Puente",
        "--version=0.1",
        "--copyright-holder=Puente contributors",
        "-o",
        str(POT),
        ".",
    ]
    update = [
        *pybabel,
        "update",
        "--no-wrap",
        "--ignore-obsolete",
        "--no-fuzzy-matching",
        "-i",
        str(POT),
        "-d",
        str(I18N),
    ]
    for argv in (extract, update):
        result = subprocess.run(argv, cwd=ROOT, check=False)  # noqa: S603 # nosec B603
        if result.returncode:
            return result.returncode
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
