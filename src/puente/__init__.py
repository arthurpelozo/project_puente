"""Puente: reporting and evidence system for harms caused by AI and neurotechnology.

The design is in ``docs/design.md``.
"""

from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("puente")
except PackageNotFoundError:  # source tree used without installing the package
    __version__ = "0.0.0"
