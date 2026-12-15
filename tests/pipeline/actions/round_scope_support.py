"""Shared fixtures for the ``round_scope: changes`` review tests (954)."""

from __future__ import annotations

from pathlib import Path

from squadron.review.models import ReviewFinding, Severity

#: A file the fixture repository's change never touches.
UNTOUCHED_FILE = "src/other.py"


def add_untouched_file(repo: Path) -> None:
    """An existing file outside the change (left in the working tree, as a reviewer sees it)."""
    (repo / UNTOUCHED_FILE).write_text("def other():\n    return 1\n", encoding="utf-8")


def inside_finding(title: str = "inside", severity: Severity = Severity.CONCERN) -> ReviewFinding:
    """A finding on the changed line (line 2 of ``src/app.py``)."""
    return ReviewFinding(
        severity=severity,
        title=title,
        description=f"{title} detail",
        category="correctness",
        location="src/app.py:2",
        location_verified=True,
    )


def outside_finding(title: str = "outside", severity: Severity = Severity.FAIL) -> ReviewFinding:
    """A finding on a line of an untouched file."""
    return ReviewFinding(
        severity=severity,
        title=title,
        description=f"{title} detail",
        category="correctness",
        location=f"{UNTOUCHED_FILE}:1",
        location_verified=True,
    )
