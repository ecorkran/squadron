"""The footer of the head-to-head report (slice 428 D11): the judge, the pairs by state, the
noise share, the cases left out, the records not comparable, the quotes and the PM's check.

Counted over the ranked (complete) cases, so the footer describes what the tables show.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from squadron.benchmark.h2h_comparable import Comparable
from squadron.benchmark.h2h_pairs import PairView
from squadron.benchmark.h2h_report_models import Footer, PairCounts, PmCheck, ReportPairState
from squadron.metrology.replay_models import PairOutcome
from squadron.metrology.slice_case_models import DiffJudgment, JudgeCheck

_PICKS = (PairOutcome.A, PairOutcome.B)


def pair_counts(complete: Mapping[str, Sequence[PairView]], over_size_limit: int | None) -> PairCounts:
    """Pairs of the ranked cases by state; a judged pair with an ``INVALID`` pick counts apart."""
    counts = dict.fromkeys(ReportPairState, 0)
    invalid = 0
    for views in complete.values():
        for view in views:
            if view.state is ReportPairState.JUDGED and view.outcome is PairOutcome.INVALID:
                invalid += 1
            else:
                counts[view.state] += 1
    return PairCounts(
        judged=counts[ReportPairState.JUDGED],
        forfeit=counts[ReportPairState.FORFEIT],
        skipped=counts[ReportPairState.SKIPPED],
        unchanged=counts[ReportPairState.UNCHANGED],
        unknown=counts[ReportPairState.UNKNOWN],
        over_size=counts[ReportPairState.OVER_SIZE],
        over_size_limit=over_size_limit,
        invalid=invalid,
        pending=counts[ReportPairState.PENDING],
    )


def _judged(complete: Mapping[str, Sequence[PairView]]) -> list[DiffJudgment]:
    return [
        view.judgment
        for views in complete.values()
        for view in views
        if view.state is ReportPairState.JUDGED and view.judgment is not None
    ]


def pm_check(checks: Sequence[JudgeCheck]) -> PmCheck:
    marks = [mark for check in checks for mark in check.reason_marks]
    return PmCheck(
        pairs=len(checks),
        same_pick=sum(check.same_pick for check in checks),
        reasons=len(marks),
        reasons_true=sum(mark.true for mark in marks),
        reasons_matter=sum(mark.matters for mark in marks),
    )


def _quotes(judgments: Sequence[DiffJudgment]) -> tuple[int, int]:
    """Quotes the judge made, and how many were found in the diff they were made about."""
    made = found = 0
    for judgment in judgments:
        for reason in (*judgment.first_reasons, *judgment.second_reasons):
            for quote, was_found in (
                (reason.quote_a, reason.quote_a_found),
                (reason.quote_b, reason.quote_b_found),
            ):
                made += quote is not None
                found += quote is not None and was_found
    return made, found


def _models(comparable: Comparable) -> tuple[str, ...]:
    """``alias = model (effort sent)`` for every writer and judge with a comparable record."""
    refs = [replay.config for _, replay in comparable.replays]
    judges = [record.judge for record in (*comparable.judgments, *comparable.over_size)]
    return tuple(
        sorted(
            {
                f"{ref.alias} = {ref.model} ({ref.effort_sent or 'default effort'})"
                for ref in (*refs, *judges)
            }
        )
    )


def build_footer(
    *,
    judge_alias: str | None,
    comparable: Comparable,
    complete: Mapping[str, Sequence[PairView]],
    cases_total: int,
    cases_incomplete: int,
) -> Footer:
    judged = _judged(complete)
    valid = [j for j in judged if j.outcome is not PairOutcome.INVALID]
    quotes, quotes_found = _quotes(judged)
    limits = [(o.created_at, o.max_prompt_chars) for o in comparable.over_size]
    newest_limit = max(limits)[1] if limits else None
    return Footer(
        judge_alias=judge_alias,
        models=_models(comparable),
        pairs=pair_counts(complete, newest_limit),
        noise_pairs=len(valid),
        noise_inconsistent=sum(j.outcome is PairOutcome.INCONSISTENT for j in valid),
        cases_total=cases_total,
        cases_ranked=len(complete),
        cases_incomplete=cases_incomplete,
        not_comparable=tuple(comparable.left_out),
        quotes=quotes,
        quotes_found=quotes_found,
        reasons_dropped=sum(j.first_reasons_dropped + j.second_reasons_dropped for j in judged),
        picks_without_reasons=sum(j.outcome in _PICKS and not j.first_reasons for j in judged),
        pm_check=pm_check([check for check in comparable.checks if check.case_id in complete]),
    )
