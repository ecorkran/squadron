"""The open check of a later review round: which earlier findings are still open (954 D6).

Slice 305's screens and judge decide it, and anything they do not decide stays open. The
earlier findings are the earlier review's CONCERN and FAIL findings; the round's changes are
measured from the earlier review's range end.
"""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING

from squadron.core.usage import UsageRecord
from squadron.pipeline.actions import ActionType
from squadron.pipeline.actions.findings_addressed import judge_residue, screen_exact_match
from squadron.pipeline.models import ActionContext
from squadron.review.addressed import verify_outcomes
from squadron.review.addressed.models import (
    FindingOutcome,
    FindingRecord,
    concern_plus,
    read_findings,
)
from squadron.review.addressed.screens import (
    RoundDiff,
    compute_diff_since,
    screen_byte_identical,
)
from squadron.review.rounds.changed_lines import round_exclusions
from squadron.review.rounds.earlier import EarlierFinding, is_open, repeat_ids

if TYPE_CHECKING:
    from squadron.pipeline.actions.review_rounds import RoundPlan

_logger = logging.getLogger(__name__)

#: The note on every earlier finding when the round changed no reviewable file.
EMPTY_ROUND_NOTE = "the round changed no reviewable file"


@dataclass(frozen=True)
class OpenCheck:
    """The result of checking the earlier findings against a round."""

    #: One per earlier finding checked, in the earlier review's order.
    earlier: tuple[EarlierFinding, ...]
    #: Ids (in the ``new_gating`` list passed in) of new findings that repeat an earlier one.
    repeats: frozenset[str]
    #: The judge's spend, or ``None`` when no judge call was made or it failed.
    usage: UsageRecord | None


def _earlier_finding(
    record: FindingRecord,
    outcome: FindingOutcome | None,
    new_ids: set[str],
    note: str | None = None,
) -> EarlierFinding:
    """One earlier finding's row; ``note`` stands in when no outcome gives one."""
    return EarlierFinding(
        finding_id=record.finding_id,
        severity=record.severity,
        location=record.location,
        title=record.summary,
        open=is_open(outcome, record, new_ids),
        screen=None if outcome is None else outcome.screen,
        note=note if outcome is None or outcome.note is None else outcome.note,
    )


def _all_open(records: Sequence[FindingRecord], note: str) -> OpenCheck:
    """Every earlier finding open, decided by nothing: the evidence could not be had."""
    return OpenCheck(
        earlier=tuple(_earlier_finding(record, None, set(), note) for record in records),
        repeats=frozenset(),
        usage=None,
    )


async def _round_diff(context: ActionContext, plan: RoundPlan) -> RoundDiff:
    """What changed since the earlier review's range end, the reviews directory aside."""
    assert plan.earlier_end is not None  # a later round always has one
    paths = [".", *(f":!{pattern}" for pattern in round_exclusions())]
    return await asyncio.to_thread(compute_diff_since, plan.earlier_end, cwd=context.cwd, paths=paths)


async def open_check(
    context: ActionContext,
    plan: RoundPlan,
    new_gating: Sequence[FindingRecord],
    *,
    judge_model: str | None,
) -> OpenCheck:
    """Decide which of the earlier review's CONCERN+ findings stay open (D6).

    ``new_gating`` is the findings this round's reviewer raised that still gate. A git
    failure or an empty round diff leaves every earlier finding open, with no judge call;
    otherwise the exact-match screen settles the findings the reviewer raised again, and
    the judge, then ``verify_outcomes``, the rest. A failed judge leaves its residue open.
    """
    records = concern_plus(read_findings(plan.earlier))
    if not records:
        return OpenCheck(earlier=(), repeats=frozenset(), usage=None)

    diff = await _round_diff(context, plan)
    if diff.failed_command is not None:
        _logger.warning(
            "review: step %s: round diff unavailable, '%s' failed; every earlier finding stays open",
            context.step_name,
            diff.failed_command,
        )
        return _all_open(records, "the round's changes could not be measured")
    if diff.is_empty:
        settled = screen_byte_identical(records, note=EMPTY_ROUND_NOTE)
        return OpenCheck(
            earlier=tuple(
                _earlier_finding(record, outcome, set())
                for record, outcome in zip(records, settled.outcomes, strict=True)
            ),
            repeats=frozenset(),
            usage=None,
        )

    screened = screen_exact_match(records, list(new_gating))
    repeats = repeat_ids(new_gating, records, screened.outcomes)
    fresh = [record for record in new_gating if record.finding_id not in repeats]
    outcomes = list(screened.outcomes)
    usage: UsageRecord | None = None
    if screened.residue:
        judge = await judge_residue(
            context,
            residue=screened.residue,
            fresh_findings=fresh,
            diff=diff,
            model=judge_model,
            action_type=ActionType.REVIEW,
        )
        if judge.failed:
            _logger.warning(
                "review: step %s: the judge failed; %d earlier finding(s) stay open",
                context.step_name,
                len(screened.residue),
            )
        outcomes.extend(
            verify_outcomes(judge.outcomes, residue=screened.residue, fresh_findings=fresh, diff=diff)
        )
        usage = judge.usage
    by_id = {outcome.finding_id: outcome for outcome in outcomes}
    new_ids = {record.finding_id for record in fresh}
    return OpenCheck(
        earlier=tuple(
            _earlier_finding(record, by_id.get(record.finding_id), new_ids) for record in records
        ),
        repeats=frozenset(repeats),
        usage=usage,
    )
