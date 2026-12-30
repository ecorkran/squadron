"""Pause a review loop when its review says the document contradicts a parent (slice 438).

A reviewer tags such a finding ``conflicts-with: <file>`` (D1). The writer gets one revise
round to bring the document back in line with the parent, which is the usual answer and
needs nobody's ruling. Only a conflict with the same file that is still there in the next
review pauses the loop for the Project Manager (D4, narrowed by the 2026-12-22 gate audit,
F16). This module picks the pausing findings and builds the question; it is the only place
the named file is checked.
"""

from __future__ import annotations

import logging
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import cast

from squadron.pipeline.actions.review_outputs import latest_review, review_file, review_input_files
from squadron.pipeline.control_params import PARENT_CONFLICT_RULING
from squadron.pipeline.models import ActionResult
from squadron.review.models import Severity

_logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ParentConflictPause:
    """Why a loop paused on a parent conflict, and where it picks up (D5)."""

    question: str
    review_file: str | None
    resume_round: int
    #: The verdict of the review that paused.
    verdict: str | None
    #: The files the pausing findings name, for messages; not part of the run record.
    files: tuple[str, ...] = ()


def _findings(review: ActionResult) -> list[dict[str, object]]:
    return [cast(dict[str, object], f) for f in review.findings if isinstance(f, dict)]


def parent_conflict_ruling(params: Mapping[str, object]) -> str | None:
    """The ruling the running loop was resumed with, or None when it has none (D7)."""
    return str(params.get(PARENT_CONFLICT_RULING, "")).strip() or None


def conflicting_files(findings: Iterable[object]) -> tuple[str, ...]:
    """The files *findings* name in ``conflicts_with``, each once, in finding order."""
    named = (cast(dict[str, object], f).get("conflicts_with") for f in findings if isinstance(f, dict))
    return tuple(dict.fromkeys(str(path) for path in named if path))


def pausing_findings(review: ActionResult, project_root: Path) -> list[dict[str, object]]:
    """The FAIL findings of *review* whose ``conflicts_with`` is a file under *project_root*.

    Every other tagged finding is logged and treated as an ordinary finding (D4).
    """
    root = project_root.resolve()
    pausing: list[dict[str, object]] = []
    for finding in _findings(review):
        named = finding.get("conflicts_with")
        if not named:
            continue
        severity = Severity(str(finding.get("severity")).upper())
        target = (root / str(named)).resolve()
        if severity is not Severity.FAIL:
            reason = f"only a {Severity.FAIL.value} finding pauses a loop"
        elif not (target.is_relative_to(root) and target.is_file()):
            reason = f"it names no file under {root}"
        else:
            pausing.append(finding)
            continue
        _logger.warning(
            "parent conflict: finding %s (%s) with conflicts-with %r does not pause: %s",
            finding.get("id"),
            severity.value,
            named,
            reason,
        )
    return pausing


def parent_conflict_question(review: ActionResult, findings: Sequence[dict[str, object]]) -> str:
    """What the Project Manager is asked: the document, each conflict, and the review."""
    documents = ", ".join(review_input_files(review)) or "(no input file recorded)"
    lines = [f"The review of {documents} found a conflict with a parent file.", ""]
    for finding in findings:
        lines.append(f"- {finding.get('summary')}")
        lines.append(f"  conflicts with: {finding.get('conflicts_with')}")
        lines.append(f"  location: {finding.get('location')}")
    lines.extend(
        [
            "",
            f"Review: {review_file(review) or '(review file not saved)'}",
            "",
            "Usual answers: the document changes to agree with the parent, or the departure stands.",
        ]
    )
    return "\n".join(lines)


def check_parent_conflict(
    results: Sequence[ActionResult],
    project_root: Path,
    resume_round: int,
    *,
    earlier: ActionResult | None,
) -> ParentConflictPause | None:
    """The pause for the latest review in *results*, or None when nothing pauses.

    The latest review is the one ``feedback: review`` builds the revise prompt from (D4).
    *earlier* is the review before it. A conflict pauses only when *earlier* named the same
    file: the writer has then had a round to settle it and did not. With no earlier review
    (the loop's first round, or the first round after a resume) nothing pauses.
    """
    review = latest_review(results)
    if review is None:
        return None
    findings = pausing_findings(review, project_root)
    if not findings:
        return None
    repeated = set(conflicting_files(_findings(earlier))) if earlier is not None else set[str]()
    first_seen = [f for f in findings if str(f.get("conflicts_with")) not in repeated]
    findings = [f for f in findings if str(f.get("conflicts_with")) in repeated]
    if first_seen:
        _logger.info(
            "parent conflict with %s seen for the first time: the writer gets one round",
            ", ".join(conflicting_files(first_seen)),
        )
    if not findings:
        return None
    return ParentConflictPause(
        question=parent_conflict_question(review, findings),
        review_file=review_file(review),
        resume_round=resume_round,
        verdict=review.verdict,
        files=conflicting_files(findings),
    )
