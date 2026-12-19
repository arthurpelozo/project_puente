"""Which of the promises shown to reporters are already enforced by tests.

The home page lists the eight hard rules in plain Spanish and says, for each,
whether it is already enforced. ``tests/unit/test_pages.py`` compares this set
with the ``hard_rule`` markers in the test suite, so the page cannot tell a
reporter that a promise is tested before a test for it exists.
"""

from __future__ import annotations

ALL_RULES: tuple[str, ...] = ("H1", "H2", "H3", "H4", "H5", "H6", "H7", "H8")

TESTED_RULES: frozenset[str] = frozenset({"H2", "H3"})
