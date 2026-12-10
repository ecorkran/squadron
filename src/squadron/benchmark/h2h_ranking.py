"""The ranking, the comparison with the shipped code and the effect of review (slice 428 D11).

Pure: pair views in, rows out. A contestant's score on a case is its mean credit over its
scored pairs there (win 1, tie or disagreement 0.5, loss 0); a contestant with no scored pair
on a case has no score there. Before/after, skipped, over-size, unchanged, unknown and
``INVALID`` pairs are in no score. No composite is computed.
"""

from __future__ import annotations

import math
from collections import defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from squadron.benchmark.diff_pairs import Contestant, ContestantKind
from squadron.benchmark.h2h_pairs import PairView
from squadron.benchmark.h2h_report_models import (
    SHIPPED,
    RankingRow,
    ReportPairState,
    ReviewEffectRow,
    ShippedRow,
)
from squadron.benchmark.paired_stats import bootstrap_mean_interval, compare_pair, pair_seed
from squadron.metrology.benchmark_replay_models import ImplementationReplay
from squadron.metrology.replay_models import PairOutcome
from squadron.replay.bradley_terry import Comparison, fit

#: A's credit for each outcome of a scored pair; ``INVALID`` never reaches it.
_CREDIT = {
    PairOutcome.A: 1.0,
    PairOutcome.B: 0.0,
    PairOutcome.TIE: 0.5,
    PairOutcome.INCONSISTENT: 0.5,
}


def contestant_name(contestant: Contestant) -> str:
    """A writer's alias, or ``shipped`` for the shipped code."""
    return SHIPPED if contestant.kind is ContestantKind.REFERENCE else contestant.label


@dataclass
class _Tally:
    wins: int = 0
    ties: int = 0
    losses: int = 0
    forfeits: int = 0

    def add(self, credit: float, *, forfeit: bool) -> None:
        self.wins += credit == 1.0
        self.ties += credit == 0.5
        self.losses += credit == 0.0
        self.forfeits += forfeit


def _credit(view: PairView) -> float:
    outcome = view.outcome
    if outcome is None:
        raise ValueError("a scored pair has an outcome")
    return _CREDIT[outcome]


def _scored(views: Sequence[PairView]) -> list[PairView]:
    return [view for view in views if view.scored]


def case_scores(views: Sequence[PairView]) -> dict[str, float]:
    """Each contestant's mean credit over its scored pairs of one case."""
    credits: dict[str, list[float]] = defaultdict(list)
    for view in _scored(views):
        credit = _credit(view)
        credits[contestant_name(view.pair.a)].append(credit)
        credits[contestant_name(view.pair.b)].append(1.0 - credit)
    return {name: math.fsum(values) / len(values) for name, values in credits.items()}


def _direct_difference(views: Sequence[PairView], first: str, second: str) -> float | None:
    """``2·share − 1`` for *first* against *second* over their pairs in one case."""
    shares: list[float] = []
    for view in _scored(views):
        a, b = contestant_name(view.pair.a), contestant_name(view.pair.b)
        if (a, b) == (first, second):
            shares.append(_credit(view))
        elif (a, b) == (second, first):
            shares.append(1.0 - _credit(view))
    return None if not shares else 2 * math.fsum(shares) / len(shares) - 1


def _tallies(case_views: Mapping[str, Sequence[PairView]]) -> dict[str, _Tally]:
    tallies: dict[str, _Tally] = defaultdict(_Tally)
    for views in case_views.values():
        for view in _scored(views):
            credit = _credit(view)
            forfeit = view.state is ReportPairState.FORFEIT
            tallies[contestant_name(view.pair.a)].add(
                credit, forfeit=forfeit and not view.pair.a.present
            )
            tallies[contestant_name(view.pair.b)].add(
                1.0 - credit, forfeit=forfeit and not view.pair.b.present
            )
    return tallies


def _strengths(case_views: Mapping[str, Sequence[PairView]]) -> dict[str, float | None]:
    comparisons = [
        Comparison(contestant_name(view.pair.a), contestant_name(view.pair.b), view.outcome)
        for views in case_views.values()
        for view in _scored(views)
        if view.outcome is not None
    ]
    return {name: strength.value for name, strength in fit(comparisons).strengths.items()}


def _row(
    benchmark_id: str,
    name: str,
    scores: Sequence[float],
    tally: _Tally,
    strength: float | None,
) -> RankingRow:
    mean = math.fsum(scores) / len(scores) if scores else None
    low, high = (
        bootstrap_mean_interval(scores, pair_seed(benchmark_id, name, name)) if scores else (None, None)
    )
    return RankingRow(
        contestant=name,
        cases=len(scores),
        mean=mean,
        low=low,
        high=high,
        strength=strength,
        wins=tally.wins,
        ties=tally.ties,
        losses=tally.losses,
        forfeits=tally.forfeits,
    )


def build_ranking(
    benchmark_id: str, names: Sequence[str], case_views: Mapping[str, Sequence[PairView]]
) -> tuple[RankingRow, ...]:
    """One row per contestant in *names*, by mean score; each row says how it compares with the next."""
    per_case = {case_id: case_scores(views) for case_id, views in case_views.items()}
    tallies, strengths = _tallies(case_views), _strengths(case_views)
    rows = [
        _row(
            benchmark_id,
            name,
            [scores[name] for scores in per_case.values() if name in scores],
            tallies.get(name, _Tally()),
            strengths.get(name),
        )
        for name in names
    ]
    rows.sort(key=lambda row: (row.mean is None, -(row.mean or 0.0), row.contestant))
    return tuple(_with_next(benchmark_id, rows, case_views))


def _with_next(
    benchmark_id: str, rows: list[RankingRow], case_views: Mapping[str, Sequence[PairView]]
) -> list[RankingRow]:
    out = list(rows)
    for index in range(len(rows) - 1):
        first, second = rows[index].contestant, rows[index + 1].contestant
        differences = [
            d
            for views in case_views.values()
            if (d := _direct_difference(views, first, second)) is not None
        ]
        result = compare_pair(differences, pair_seed(benchmark_id, first, second))
        out[index] = rows[index].model_copy(
            update={"versus_next": result.verdict, "versus_next_cases": result.n}
        )
    return out


def against_shipped(
    writers: Sequence[str], case_views: Mapping[str, Sequence[PairView]]
) -> tuple[ShippedRow, ...]:
    """Per writer, its scored pairs against the shipped code."""
    rows: list[ShippedRow] = []
    for writer in writers:
        tally = _Tally()
        for views in case_views.values():
            for view in _scored(views):
                if view.pair.versus_reference and contestant_name(view.pair.a) == writer:
                    tally.add(_credit(view), forfeit=False)
        rows.append(ShippedRow(writer=writer, wins=tally.wins, ties=tally.ties, losses=tally.losses))
    return tuple(rows)


def review_effect(
    writers: Sequence[str],
    case_views: Mapping[str, Sequence[PairView]],
    revisions: Mapping[str, int],
) -> tuple[ReviewEffectRow, ...]:
    """Per writer, over its before/after pairs: after better, tie, before better, unchanged, unknown."""
    rows: list[ReviewEffectRow] = []
    for writer in writers:
        counts: dict[str, int] = defaultdict(int)
        for views in case_views.values():
            for view in views:
                if view.pair.before_after and contestant_name(view.pair.b) == writer:
                    counts[_effect_kind(view)] += 1
        rows.append(
            ReviewEffectRow(
                writer=writer,
                after_better=counts["after"],
                tie=counts["tie"],
                before_better=counts["before"],
                unchanged=counts["unchanged"],
                unknown=counts["unknown"],
                over_size=counts["over_size"],
                invalid=counts["invalid"],
                skipped=counts["skipped"],
                revisions_run=revisions.get(writer, 0),
            )
        )
    return tuple(rows)


def _effect_kind(view: PairView) -> str:
    match view.state:
        case ReportPairState.UNCHANGED:
            return "unchanged"
        case ReportPairState.UNKNOWN:
            return "unknown"
        case ReportPairState.OVER_SIZE:
            return "over_size"
        case ReportPairState.SKIPPED:
            return "skipped"
        case ReportPairState.JUDGED:
            return {
                PairOutcome.A: "before",
                PairOutcome.B: "after",
                PairOutcome.TIE: "tie",
                PairOutcome.INCONSISTENT: "tie",
            }.get(view.outcome or PairOutcome.INVALID, "invalid")
        case _:
            return "ignored"


def revisions_by_writer(replays: Sequence[tuple[str, ImplementationReplay]]) -> dict[str, int]:
    """Revisions the review loop ran, summed per writer alias."""
    total: dict[str, int] = defaultdict(int)
    for _, replay in replays:
        if replay.review_loop is not None:
            total[replay.config.alias] += replay.review_loop.revisions_run
    return dict(total)
