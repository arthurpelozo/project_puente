"""Shared fixtures and the hard-rule ledger.

Tests that enforce a rule from design section 3.1 carry ``@pytest.mark.hard_rule("Hn")``.
At the end of every run pytest prints which rules have passing tests. With
``PUENTE_ENFORCE_HARD_RULES=1`` (set in CI) the run fails if a rule scheduled
for the current phase or an earlier one has no passing test, so a phase
cannot be closed while one of its rules is untested.
"""

from __future__ import annotations

import importlib.util
import os
import sys
import tomllib
from collections.abc import Generator, Iterator
from pathlib import Path
from types import ModuleType

import pytest
from fastapi.testclient import TestClient

from puente.config import Settings
from puente.web.app import PuenteApp, create_app

ROOT = Path(__file__).resolve().parents[1]

#: rule id -> (short description, phase in which its first tests are due)
HARD_RULES: dict[str, tuple[str, int]] = {
    "H1": ("identity and contact data apart from case content", 2),
    "H2": ("no third-party services at runtime", 0),
    "H3": ("no IP or user agent logged on intake routes", 0),
    "H4": ("no public link of a product to a harm below T3", 5),
    "H5": ("aggregates only, cells below k=5 suppressed", 5),
    "H6": ("purpose-specific, revocable consent for further use", 2),
    "H7": ("uploads stripped of metadata and encrypted", 3),
    "H8": ("counts never labelled as prevalence or incidence", 5),
}

_collected = pytest.StashKey[dict[str, int]]()
_passed = pytest.StashKey[dict[str, int]]()


def current_phase() -> int:
    with (ROOT / "pyproject.toml").open("rb") as fh:
        return int(tomllib.load(fh)["tool"]["puente"]["current_phase"])


def _rules_of(item: pytest.Item) -> set[str]:
    rules: set[str] = set()
    for mark in item.iter_markers("hard_rule"):
        rules.update(mark.args)
    return rules


def pytest_configure(config: pytest.Config) -> None:
    config.stash[_collected] = dict.fromkeys(HARD_RULES, 0)
    config.stash[_passed] = dict.fromkeys(HARD_RULES, 0)


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    counts = config.stash[_collected]
    for item in items:
        for rule in _rules_of(item):
            if rule not in HARD_RULES:
                raise pytest.UsageError(f"{item.nodeid}: unknown hard rule {rule!r}")
            counts[rule] += 1


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(
    item: pytest.Item, call: pytest.CallInfo[None]
) -> Generator[None, pytest.TestReport, pytest.TestReport]:
    report = yield
    if report.when == "call" and report.passed:
        for rule in _rules_of(item):
            item.config.stash[_passed][rule] += 1
    return report


def _missing_rules(config: pytest.Config) -> list[str]:
    phase = current_phase()
    passed = config.stash[_passed]
    return [r for r, (_, due) in HARD_RULES.items() if due <= phase and passed[r] == 0]


def pytest_terminal_summary(
    terminalreporter: pytest.TerminalReporter, config: pytest.Config
) -> None:
    phase = current_phase()
    collected, passed = config.stash[_collected], config.stash[_passed]
    terminalreporter.section(f"hard rules (design 3.1), current phase {phase}")
    for rule, (description, due) in HARD_RULES.items():
        if passed[rule]:
            state = f"{passed[rule]} passing"
        elif due <= phase:
            state = "MISSING"
        else:
            state = f"due in phase {due}"
        terminalreporter.write_line(
            f"{rule}  {state:<16} {collected[rule]:>3} collected  {description}"
        )


def pytest_sessionfinish(session: pytest.Session, exitstatus: int) -> None:
    if os.environ.get("PUENTE_ENFORCE_HARD_RULES") != "1":
        return
    missing = _missing_rules(session.config)
    if missing and exitstatus == pytest.ExitCode.OK:
        session.exitstatus = pytest.ExitCode.TESTS_FAILED
        reporter = session.config.pluginmanager.get_plugin("terminalreporter")
        if reporter is not None:
            reporter.write_line(f"hard rules without passing tests: {', '.join(missing)}", red=True)


@pytest.fixture
def settings() -> Settings:
    # _env_file=None: a developer's local deploy/.env must not change test results.
    return Settings(env="test", _env_file=None)


@pytest.fixture
def app(settings: Settings) -> PuenteApp:
    return create_app(settings)


@pytest.fixture
def client(app: PuenteApp) -> Iterator[TestClient]:
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(scope="session")
def repo_root() -> Path:
    return ROOT


@pytest.fixture(scope="session")
def third_party_checker() -> ModuleType:
    """``scripts/check_third_party.py`` loaded as a module (scripts/ is not a package)."""
    path = ROOT / "scripts" / "check_third_party.py"
    spec = importlib.util.spec_from_file_location("check_third_party", path)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # dataclasses look their module up here
    spec.loader.exec_module(module)
    return module
