"""Domain logic with no I/O: models, tier state machine, consent, suppression.

Nothing in this package may touch the network, the filesystem, a database or
a clock it was not handed. Every other package depends on ``core``; ``core``
depends on nothing in Puente. ``tests/unit/test_architecture.py`` enforces
both rules on every commit.
"""
