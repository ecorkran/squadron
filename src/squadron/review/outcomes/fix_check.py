"""Check a ``fixed`` answer against the files the round changed (slice 955, D4). Pure."""

from __future__ import annotations

from collections.abc import Sequence

from squadron.review.addressed.screens import RoundDiff
from squadron.review.addressed.verification import diff_touches
from squadron.review.cited_paths import location_path
from squadron.review.outcomes.vocabulary import FixCheck


def _cited_file(
    finding_location: str | None, part_file: str | None, input_files: Sequence[str]
) -> str | None:
    """The file the finding is about: its location's path, else its part, else the only input."""
    if finding_location and (path := location_path(finding_location)) is not None:
        return path
    if part_file:
        return part_file
    return input_files[0] if len(input_files) == 1 else None


def check_fixed(
    finding_location: str | None,
    part_file: str | None,
    input_files: Sequence[str],
    diff: RoundDiff | None,
    base_clean: bool,
) -> FixCheck:
    """Whether the cited file changed. *diff* is ``None`` when HEAD could not be read.

    ``NOT_CHECKED`` when the diff says nothing about the round: work already uncommitted at
    the start cannot be told from the round's.
    """
    if not base_clean or diff is None or diff.failed_command is not None:
        return FixCheck.NOT_CHECKED
    cited = _cited_file(finding_location, part_file, input_files)
    if cited is None:
        return FixCheck.NOT_CHECKED
    return FixCheck.TOUCHED if diff_touches(cited, diff.changed_paths) else FixCheck.UNTOUCHED
