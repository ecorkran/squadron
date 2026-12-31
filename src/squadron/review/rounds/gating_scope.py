"""Which findings gate: a finding outside the change is listed, not gating (954 D1, D2).

``outside_reason`` is the pure rule. ``apply_gating_scope`` is the one function that applies
it, called by the CLI code review, the pipeline review and the later round. It moves
findings out of ``ReviewResult.findings``, so the verdict, the reviser's feedback, the
outcome record and the convergence count, which all read ``findings``, never see them.
"""

from __future__ import annotations

import dataclasses
import logging
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from squadron.review.addressed.verification import paths_match
from squadron.review.cited_paths import UNVERIFIED_LOCATION, location_path, location_span
from squadron.review.coverage import hold_from_pass
from squadron.review.models import (
    ReviewFinding,
    ReviewResult,
    Severity,
    Verdict,
    VerdictSource,
)
from squadron.review.parsers import merged_verdict
from squadron.review.rounds.changed_lines import (
    CHANGED_LINES_MARGIN,
    ChangedLines,
    compute_changed_lines,
    round_exclusions,
)
from squadron.review.templates import BuiltinReviewTemplate

_logger = logging.getLogger(__name__)

#: Severities that gate. NOTE and PASS never did, so they are not classified (D1).
_GATING_SEVERITIES = frozenset({Severity.CONCERN, Severity.FAIL})
#: Verdict sources the move may re-derive; UNKNOWN verdicts and IMPOSED ones never change.
_RE_DERIVABLE = frozenset({VerdictSource.STATED, VerdictSource.DERIVED})
_RE_DERIVABLE_VERDICTS = frozenset({Verdict.CONCERNS, Verdict.FAIL})


class OutsideReason(StrEnum):
    """Why a finding does not gate (D2). The table shows the value."""

    PRE_EXISTING = "pre-existing"
    EARLIER_CODE = "earlier-code"


@dataclass(frozen=True)
class OutsideFinding:
    """A finding moved out of ``findings``, with the reason."""

    finding: ReviewFinding
    reason: OutsideReason


@dataclass(frozen=True)
class OutsideChange:
    """The findings moved out of a review, and the verdict before the move lowered it."""

    findings: list[OutsideFinding]
    verdict_before: Verdict | None = None


def _inside_span(span: tuple[int, int], ranges: list[tuple[int, int]]) -> bool:
    """Whether ``span``, widened by the margin on both sides, overlaps any range."""
    low, high = span[0] - CHANGED_LINES_MARGIN, span[1] + CHANGED_LINES_MARGIN
    return any(first <= high and last >= low for first, last in ranges)


def _outside(path: str, span: tuple[int, int] | None, changes: ChangedLines) -> bool:
    """D1's two "outside" conditions, for a finding that passed the "keeps gating" checks."""
    listed = [changed for changed in changes.paths if paths_match(changed, path)]
    if not listed:
        return True  # an existing file the diff does not list
    if span is None:
        return False  # path#symbol or a bare path in a changed file
    for changed in listed:
        ranges = changes.ranges.get(changed)
        if ranges is None or _inside_span(span, ranges):
            return False  # no hunk: the file is wholly changed
    return True


def outside_reason(
    finding: ReviewFinding,
    whole: ChangedLines,
    round_changes: ChangedLines | None = None,
    *,
    exists: Callable[[str], bool],
) -> OutsideReason | None:
    """Why ``finding`` does not gate, or ``None`` when it does. Pure: ``exists`` is injected.

    D1's order: NOTE and PASS are not classified; then every "keeps gating" condition;
    then the two "outside" conditions. Outside the whole range is ``pre-existing``; inside
    it but outside the round's lines (when a round is given) is ``earlier-code`` (D5).
    """
    if finding.severity not in _GATING_SEVERITIES:
        return None
    location = finding.location
    if location is None or location == UNVERIFIED_LOCATION:
        return None
    path = location_path(location)
    if path is None:
        return None  # malformed
    span = location_span(location)
    if span is not None and finding.location_verified is not True:
        return None  # checked and wrong, or never checked
    if not exists(path):
        return None
    if _outside(path, span, whole):
        return OutsideReason.PRE_EXISTING
    if round_changes is not None and _outside(path, span, round_changes):
        return OutsideReason.EARLIER_CODE
    return None


def _command_for(diff_range: str) -> str:
    return f"git diff -U0 {diff_range}"


def _rederive_verdict(result: ReviewResult) -> Verdict | None:
    """Re-derive ``result.verdict`` after a move; the verdict before it, when it changed."""
    if result.verdict not in _RE_DERIVABLE_VERDICTS:
        return None
    if result.verdict_source not in _RE_DERIVABLE:
        return None
    before = result.verdict
    complete = result.recipe.complete if result.recipe is not None else True
    after = hold_from_pass(result, merged_verdict(result.findings, complete))
    if after == before:
        return None
    result.verdict = after
    result.verdict_source = VerdictSource.DERIVED
    return before


def _drop_reviewers(result: ReviewResult, kept: list[int]) -> None:
    """Remove the moved findings' entries from a recipe's ``finding_reviewers``."""
    recipe = result.recipe
    if recipe is None or not recipe.finding_reviewers:
        return
    reviewers = tuple(recipe.finding_reviewers[index] for index in kept)
    result.recipe = dataclasses.replace(recipe, finding_reviewers=reviewers)


def apply_gating_scope(
    result: ReviewResult,
    whole_range: str,
    cwd: str,
    round_range: str | None = None,
) -> None:
    """Move the findings that do not gate into ``result.outside_change`` (D2).

    The whole range's changed lines are taken with no exclusion (D1); a round range's with
    the reviews directory excluded (D5). When git cannot answer nothing moves and every
    finding gates, with one WARNING naming the command.

    The verdict is re-derived through ``merged_verdict`` (design D2 names
    ``verdict_from_findings``): the same rule, plus that an incomplete recipe never
    passes, and neither does a review that read too little.
    It is touched only when it changes; ``stated_verdict`` is never written here.
    """
    whole = compute_changed_lines(whole_range, cwd)
    if whole is None:
        _logger.warning("%s failed: every finding keeps gating.", _command_for(whole_range))
        return
    round_changes: ChangedLines | None = None
    if round_range is not None:
        round_changes = compute_changed_lines(round_range, cwd, round_exclusions())
        if round_changes is None:
            _logger.warning("%s failed: every finding keeps gating.", _command_for(round_range))
            return

    def exists(path: str) -> bool:
        return (Path(cwd) / path).exists() or any(paths_match(path, c) for c in whole.paths)

    kept: list[int] = []
    outside: list[OutsideFinding] = []
    for index, finding in enumerate(result.findings):
        reason = outside_reason(finding, whole, round_changes, exists=exists)
        if reason is None:
            kept.append(index)
        else:
            outside.append(OutsideFinding(finding, reason))
    if not outside:
        return
    _drop_reviewers(result, kept)
    result.findings = [result.findings[index] for index in kept]
    before = _rederive_verdict(result)
    result.outside_change = OutsideChange(outside, verdict_before=before)


def apply_code_diff_scope(template_name: str, inputs: Mapping[str, str], result: ReviewResult) -> None:
    """Apply the rule to a code review that has a diff, as ``sq review code`` does (D3).

    A review with ``--files`` or no scope has no diff, and nothing is moved.
    """
    diff = inputs.get("diff")
    if template_name == BuiltinReviewTemplate.CODE and diff:
        apply_gating_scope(result, diff, inputs.get("cwd") or ".")
