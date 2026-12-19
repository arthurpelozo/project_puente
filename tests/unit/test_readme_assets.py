"""The README's figures and badges match the data they are drawn from."""

from __future__ import annotations

import re
from pathlib import Path

import readme_assets as ra
from puente.web.promises import ALL_RULES, TESTED_RULES

ROOT = Path(__file__).resolve().parents[2]


def test_committed_assets_are_fresh() -> None:
    # A stale badge would show a number the repository no longer supports.
    stale = [p.relative_to(ROOT).as_posix() for p in ra.stale(ra.render())]
    assert stale == [], "run: uv run python scripts/readme_assets.py"


def test_assets_load_nothing_from_outside() -> None:
    for path in ra.render():
        text = path.read_text(encoding="utf-8")
        hrefs = re.findall(r'(?:href|src)="([^"#][^"]*)"', text)
        assert hrefs == [], path
        assert "@import" not in text, path
        assert "url(http" not in text, path


def test_animations_stop_for_reduced_motion() -> None:
    for path in ra.render():
        text = path.read_text(encoding="utf-8")
        if "animation:" in text:
            assert "prefers-reduced-motion: reduce" in text, path


def test_readme_points_only_at_files_that_exist() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    targets = re.findall(r'(?:src|srcset|href)="([^"]+)"', readme)
    targets += re.findall(r"\]\(([^)\s]+)\)", readme)
    local = {t.split("#")[0] for t in targets if not t.startswith(("http", "#", "mailto:"))}
    missing = sorted(t for t in local if t and not (ROOT / t).exists())
    assert missing == []


def test_promise_badge_counts_tested_rules() -> None:
    svg = ra.badges()["promises"]
    assert f"{len(TESTED_RULES)} of {len(ALL_RULES)}" in svg


def test_oecd_badge_adds_up_to_29_criteria() -> None:
    counts = ra.oecd_status_counts()
    assert sum(counts.values()) == 29
    assert f"{counts['mapped']} mapped · {counts['partial']} partial · of 29" in ra.badges()["oecd"]


def test_long_words_are_fitted_into_their_box() -> None:
    assert "textLength" in ra._squeeze("Electroencephalography", 16, 194)
    assert ra._squeeze("Band power", 16, 194) == ""
