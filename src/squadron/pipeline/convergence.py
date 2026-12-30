"""Decide whether a review-and-revise loop has stopped converging (slice 952).

A loop that sets ``on_not_converging`` compares its two latest reviews. When the later
one is no better, another revise round is unlikely to help, so the loop pauses instead
(D1). This module holds the rule, the reviewed document's size, and the pause record;
the text the operator reads is built by the callers.
"""

from __future__ import annotations

import logging
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import cast

from squadron.config.keys import DOCUMENT_MAX_LINES_KEY
from squadron.config.manager import check_positive_int, get_config
from squadron.documents.frontmatter import split_document
from squadron.pipeline.actions.review_outputs import review_input_files
from squadron.pipeline.loop_config import LoopCondition
from squadron.pipeline.models import ActionResult
from squadron.review.models import Severity

_logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ComparedReview:
    """One review of a compared pair: its verdict and its findings per severity."""

    verdict: str
    counts: dict[str, int]


@dataclass(frozen=True)
class NotConvergingPause:
    """Why a loop paused as not converging, and where it picks up (D5)."""

    review_file: str | None
    resume_round: int
    #: The verdict of the later review.
    verdict: str | None
    #: The two reviews the rule compared, earlier first.
    compared_reviews: tuple[ComparedReview, ComparedReview]
    #: The later review's first input file, and its body line count.
    document_path: str | None
    document_lines: int | None
    #: ``pipeline.document_max_lines``; None when unset.
    max_lines: int | None

    @property
    def split_advised(self) -> bool:
        """Whether the document is known to be over a configured limit."""
        if self.max_lines is None or self.document_lines is None:
            return False
        return self.document_lines > self.max_lines


def severity_counts(findings: Iterable[object]) -> dict[str, int]:
    """How many of *findings* have each severity, keyed by lowercase name, worst first.

    Raises ``ValueError`` for an entry that is not a finding dict or has an unknown
    severity.
    """
    ordered = (Severity.FAIL, Severity.CONCERN, Severity.NOTE, Severity.PASS)
    counts = {severity: 0 for severity in ordered}
    for finding in findings:
        if not isinstance(finding, dict):
            raise ValueError(f"a finding is not a mapping: {finding!r}")
        value = cast(dict[str, object], finding).get("severity")
        counts[Severity(str(value).upper())] += 1
    return {severity.value.lower(): count for severity, count in counts.items()}


def _cannot_compare(reason: str) -> None:
    _logger.warning("convergence: the two latest reviews cannot be compared: %s", reason)


def _blocking(counts: dict[str, int]) -> int:
    return counts[Severity.FAIL.value.lower()] + counts[Severity.CONCERN.value.lower()]


def compare_reviews(
    earlier: ActionResult | None, later: ActionResult | None, accept: LoopCondition
) -> tuple[ComparedReview, ComparedReview] | None:
    """The compared pair when the loop is not converging (D1), else None."""
    if earlier is None or later is None:
        return None
    if earlier.verdict is None or later.verdict is None:
        _cannot_compare("a review has no verdict")
        return None
    if review_input_files(earlier) != review_input_files(later):
        return None
    if accept.met_by_verdict(earlier.verdict) or accept.met_by_verdict(later.verdict):
        return None
    try:
        before = ComparedReview(earlier.verdict, severity_counts(earlier.findings))
        after = ComparedReview(later.verdict, severity_counts(later.findings))
    except ValueError as exc:
        # Not a fault of the run: the loop goes on, as for any pair it cannot compare.
        _cannot_compare(str(exc))
        return None
    if not _blocking(before.counts) or not _blocking(after.counts):
        _cannot_compare("a review falls short with no FAIL or CONCERN finding")
        return None
    fail = Severity.FAIL.value.lower()
    if after.counts[fail] < before.counts[fail]:
        return None
    if _blocking(after.counts) < _blocking(before.counts):
        return None
    return before, after


def read_document_max_lines(cwd: str) -> int | None:
    """``pipeline.document_max_lines`` as *cwd* configures it, or None when unset.

    Raises ``ValueError`` naming the key for anything but a positive integer.
    """
    value = get_config(DOCUMENT_MAX_LINES_KEY, cwd=cwd)
    if value is None:
        return None
    return check_positive_int(DOCUMENT_MAX_LINES_KEY, value)


def document_line_count(path: str, cwd: str) -> int | None:
    """The body lines of the document at *path* (under *cwd*), or None if unreadable."""
    try:
        text = (Path(cwd) / path).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        # The size only informs a message; the pause is recorded without it.
        _logger.warning("convergence: cannot count the lines of %s: %s", path, exc)
        return None
    split = split_document(text)
    if split is None:
        return len(text.splitlines())
    _, _, body = split
    # The body starts with the rest of the closing fence line.
    return len(body.partition("\n")[2].splitlines())
