"""The report for a public benchmark (slice 429 D9).

Built from replays and ``PublicGrade`` records; 425's grade matrix is not used, because it reads
``ImplementationGrade`` only and its row has no arm. A row is a config identity and an arm. A
case is compared when every row has a replay for every planned sample and every committed
replay has a grade under the report's grader. A harness absence in any replay or grade of a case
drops the case from every row, so rows are always compared on the same cases.
"""

from __future__ import annotations

import itertools
import logging
import math
import statistics
from collections import Counter, defaultdict
from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass

from squadron.benchmark.grade_matrix import RowKey, row_key_of, row_key_of_config
from squadron.benchmark.pair_row import PairRow
from squadron.benchmark.paired_stats import compare_pair, pair_seed, paired_differences
from squadron.benchmark.public_grade_plan import PublicGraderIdentity
from squadron.benchmark.report_public_models import (
    TRAINING_DATA_LINE,
    PublicCounts,
    PublicPair,
    PublicReport,
    PublicRow,
)
from squadron.benchmark.report_rows import mean_or_none
from squadron.metrology.benchmark_models import BenchmarkCase
from squadron.metrology.benchmark_replay_enums import AbsenceClass, ReplayArm
from squadron.metrology.benchmark_replay_models import BenchmarkRun, ImplementationReplay
from squadron.metrology.public_case_models import PublicGrade

_logger = logging.getLogger(__name__)

RowId = tuple[RowKey, ReplayArm]


@dataclass(frozen=True)
class Sample:
    """One planned sample of one row on one case, as the report reads it."""

    replay: ImplementationReplay
    grade: PublicGrade | None
    #: ``True`` or ``False``, or ``None`` when the sample has no result yet or lost to the harness.
    resolved: bool | None
    harness: bool
    #: Set when a config absence (in the replay or in its grade) made the sample a fail.
    config_absence: str | None


def _classify(replay: ImplementationReplay, grade: PublicGrade | None) -> Sample:
    if replay.absence is AbsenceClass.HARNESS or replay.leak_flagged:
        return Sample(replay, grade, None, True, None)
    if replay.absence is AbsenceClass.CONFIG:
        return Sample(replay, grade, False, False, replay.outcome.value)
    if grade is None:
        return Sample(replay, grade, None, False, None)
    if grade.absence is None:
        return Sample(replay, grade, grade.resolved, False, None)
    if grade.absence_class is AbsenceClass.HARNESS:
        return Sample(replay, grade, None, True, None)
    return Sample(replay, grade, False, False, grade.absence.value)


def _row_id_text(row: RowKey, arm: ReplayArm) -> str:
    return f"{row.identity_text}|{arm.value}"


def _index_samples(
    replays: Sequence[tuple[str, ImplementationReplay]],
    grades: Collection[PublicGrade],
    grader: PublicGraderIdentity,
) -> dict[str, dict[RowId, dict[int, Sample]]]:
    """Samples by case, row and sample number; grades under another grader are not read."""
    grade_of = {grade.replay_id: grade for grade in grades if grade.grader_digest == grader.digest}
    by_case: dict[str, dict[RowId, dict[int, Sample]]] = defaultdict(lambda: defaultdict(dict))
    for replay_id, replay in replays:
        row_id = (row_key_of(replay), replay.arm)
        samples = by_case[replay.case_id][row_id]
        if replay.sample in samples:
            _logger.error("duplicate replay of %s sample %d: %s", replay.case_id, replay.sample, row_id)
            raise ValueError(
                f"case {replay.case_id} sample {replay.sample} of config {replay.config.alias} "
                f"({replay.arm.value}) is recorded twice in one benchmark"
            )
        samples[replay.sample] = _classify(replay, grade_of.get(replay_id))
    return by_case


def _case_status(
    by_row: Mapping[RowId, Mapping[int, Sample]], rows: Sequence[RowId], samples: int
) -> str:
    """``dropped`` (a harness absence anywhere), ``incomplete`` or ``compared``."""
    found = [by_row.get(row, {}) for row in rows]
    if any(sample.harness for per_row in found for sample in per_row.values()):
        return "dropped"
    for per_row in found:
        planned_present = all(
            n in per_row and (per_row[n].resolved is not None) for n in range(samples)
        )
        if not planned_present:
            return "incomplete"
    return "compared"


def _planned_rows(run: BenchmarkRun) -> list[tuple[RowId, str]]:
    """Every config under every arm, with the alias that labels it; split by neither prompt nor
    anything else, since a public benchmark's configs are the run's own."""
    rows: dict[RowId, str] = {}
    for config in run.configs:
        for arm in ReplayArm:
            rows.setdefault((row_key_of_config(config), arm), config.alias)
    return sorted(rows.items(), key=lambda item: _row_id_text(*item[0]))


def _row(
    row_id: RowId, alias: str, compared: Sequence[Mapping[int, Sample]], samples: int
) -> PublicRow:
    flat = [sample for per_case in compared for sample in per_case.values()]
    fractions = [
        sum(bool(sample.resolved) for sample in per_case.values()) / len(per_case)
        for per_case in compared
    ]
    priced = [s.replay.cost_usd for s in flat if s.replay.cost_usd is not None]
    total = math.fsum(priced) if priced else None
    resolved = sum(bool(sample.resolved) for sample in flat)
    row, arm = row_id
    review = math.fsum(
        s.replay.review_loop.review_cost_usd or 0.0 for s in flat if s.replay.review_loop is not None
    )
    graded = [s.grade for s in flat if s.grade is not None]
    return PublicRow(
        label=f"{alias} {arm.value}",
        alias=alias,
        arm=arm,
        identity=_row_id_text(row, arm),
        cases=len(compared),
        samples=samples,
        resolved_fraction=mean_or_none(fractions),
        config_absences=dict(Counter(s.config_absence for s in flat if s.config_absence)),
        test_files_edited=sum(g.test_files_edited for g in graded),
        replays_editing_tests=sum(1 for g in graded if g.test_files_edited > 0),
        mean_cost_usd=None if total is None else total / len(priced),
        total_cost_usd=total,
        resolved_replays=resolved,
        cost_per_resolved_usd=None if total is None or resolved == 0 else total / resolved,
        review_share=_review_share(arm, total, review),
        unpriced_replays=len(flat) - len(priced),
    )


def _review_share(arm: ReplayArm, total: float | None, review: float) -> float | None:
    if arm is not ReplayArm.REVIEW_LOOP or not total:
        return None
    return review / total


def _case_costs(per_case: Mapping[int, Sample]) -> float | None:
    priced = [s.replay.cost_usd for s in per_case.values() if s.replay.cost_usd is not None]
    return statistics.fmean(priced) if priced else None


def _pair(
    benchmark_id: str,
    a: tuple[PublicRow, Mapping[str, Mapping[int, Sample]]],
    b: tuple[PublicRow, Mapping[str, Mapping[int, Sample]]],
    loop_pair: bool,
) -> PublicPair:
    (row_a, cases_a), (row_b, cases_b) = a, b
    fractions_a = {c: _fraction(per) for c, per in cases_a.items()}
    fractions_b = {c: _fraction(per) for c, per in cases_b.items()}
    comparison = compare_pair(
        paired_differences(fractions_a, fractions_b),
        pair_seed(benchmark_id, row_a.identity, row_b.identity),
    )
    cost_differences: list[float] = []
    for case_id in sorted(cases_a):
        cost_a, cost_b = _case_costs(cases_a[case_id]), _case_costs(cases_b[case_id])
        if cost_a is not None and cost_b is not None:
            cost_differences.append(cost_a - cost_b)
    return PublicPair(
        comparison=PairRow(
            label_a=row_a.label,
            label_b=row_b.label,
            n_cases=comparison.n,
            mean_difference=comparison.mean,
            low=comparison.low,
            high=comparison.high,
            verdict=comparison.verdict,
        ),
        mean_cost_difference_usd=mean_or_none(cost_differences),
        loop_pair=loop_pair,
    )


def _fraction(per_case: Mapping[int, Sample]) -> float:
    return sum(bool(sample.resolved) for sample in per_case.values()) / len(per_case)


def _pairs(
    benchmark_id: str,
    rows: Sequence[tuple[RowId, PublicRow, Mapping[str, Mapping[int, Sample]]]],
) -> tuple[PublicPair, ...]:
    """Each config's loop-on against its loop-off first, then every other pair of rows."""
    loops = [
        (on, off)
        for on, off in itertools.permutations(rows, 2)
        if on[0][0] == off[0][0]
        and on[0][1] is ReplayArm.REVIEW_LOOP
        and off[0][1] is ReplayArm.PRODUCER_ONLY
    ]
    others = [
        (a, b) for a, b in itertools.combinations(rows, 2) if a[0][0] != b[0][0] or a[0][1] is b[0][1]
    ]
    ordered = [(on, off, True) for on, off in loops] + [(a, b, False) for a, b in others]
    return tuple(_pair(benchmark_id, (a[1], a[2]), (b[1], b[2]), loop) for a, b, loop in ordered)


def build_public_report(
    run: BenchmarkRun,
    cases: Mapping[str, BenchmarkCase],
    replays: Sequence[tuple[str, ImplementationReplay]],
    grades: Collection[PublicGrade],
    grader: PublicGraderIdentity,
) -> PublicReport:
    """The public report of *run* under *grader*; a case with no replay yet is incomplete."""
    planned = _planned_rows(run)
    row_ids = [row_id for row_id, _ in planned]
    by_case = _index_samples(replays, grades, grader)
    status = {
        case_id: _case_status(by_case.get(case_id, {}), row_ids, run.samples) for case_id in cases
    }
    compared_ids = sorted(case_id for case_id, state in status.items() if state == "compared")
    rows: list[tuple[RowId, PublicRow, Mapping[str, Mapping[int, Sample]]]] = []
    for row_id, alias in planned:
        per_case = {case_id: by_case[case_id][row_id] for case_id in compared_ids}
        rows.append((row_id, _row(row_id, alias, list(per_case.values()), run.samples), per_case))
    counts = Counter(status.values())
    return PublicReport(
        benchmark_id=run.benchmark_id,
        harness_version=grader.harness_version,
        dataset_revision=grader.dataset_revision,
        training_data_notice=TRAINING_DATA_LINE,
        counts=PublicCounts(
            planned=len(cases),
            compared=len(compared_ids),
            dropped=counts["dropped"],
            incomplete=counts["incomplete"],
        ),
        rows=tuple(row for _, row, _ in rows),
        pairs=_pairs(run.benchmark_id, rows),
    )
