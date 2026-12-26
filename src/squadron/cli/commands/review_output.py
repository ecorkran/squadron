"""Where a review command prints its result."""

from __future__ import annotations

from enum import StrEnum


class OutputMode(StrEnum):
    """The ``--output`` values."""

    TERMINAL = "terminal"
    JSON = "json"
    FILE = "file"
