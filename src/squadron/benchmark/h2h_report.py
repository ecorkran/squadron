"""``build_h2h_report``: the head-to-head report of one slice-case benchmark (slice 428 D11).

Built from stored records only: replays, judgments, over-size pairs, judge checks and grades.
It does not go through ``GradeMatrix``: no exclusion removes a case or a result. A case is
ranked only when every replay of it is recorded and no pair of it is pending; every other case
is left out of every table and counted in the footer.
"""

from __future__ import annotations

import logging
from collections import defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from squadron.benchmark.h2h_comparable import (
    Comparable,
    comparable_grades,
    comparable_judging,
    comparable_replays,
)
from squadron.benchmark.h2h_footer import build_footer
from squadron.benchmark.h2h_measures import (
    SnapshotReader,
    shipped_measures,
    writer_measures,
)
from squadron.benchmark.h2h_pairs import (
    DiffReader,
    PairView,
    case_complete,
    case_pair_views,
    expected_replays,
)
from squadron.benchmark.h2h_ranking import (
    against_shipped,
    build_ranking,
    review_effect,
    revisions_by_writer,
)
from squadron.benchmark.h2h_report_models import (
    SHIPPED,
    H2HReport,
    MeasureRow,
    NotComparable,
    ReportPairState,
)
from squadron.metrology.benchmark_models import BenchmarkCase
from squadron.metrology.benchmark_replay_models import BenchmarkRun, ImplementationReplay
from squadron.metrology.grade_models import GradeResult
from squadron.metrology.grade_records import ImplementationGrade, ReferenceGrade
from squadron.metrology.slice_case_models import DiffJudgment, JudgeCheck, OverSizePair

_logger = logging.getLogger(__name__)

ReplayRecord = tuple[str, ImplementationReplay]


@dataclass(frozen=True)
class H2HInputs:
    """Everything the report reads, as stored; the readers fetch sidecars by sha256."""

    run: BenchmarkRun
    cases: Mapping[str, BenchmarkCase]
    replays: Sequence[ReplayRecord]
    judgments: Sequence[DiffJudgment]
    over_size: Sequence[OverSizePair]
    checks: Sequence[JudgeCheck]
    grades: Sequence[ImplementationGrade]
    reference_grades: Sequence[ReferenceGrade]
    read_diff: DiffReader
    read_snapshot: SnapshotReader
    judge_alias: str | None


def select_comparable(inputs: H2HInputs) -> Comparable:
    """The records the report may compare, and what was left out of them."""
    left_out: list[NotComparable] = []
    replays = comparable_replays(inputs.run, inputs.replays, left_out)
    grades, references = comparable_grades(replays, inputs.grades, inputs.reference_grades, left_out)
    judgments, over_size, checks = comparable_judging(
        inputs.judgments, inputs.over_size, inputs.checks, left_out
    )
    return Comparable(replays, grades, references, judgments, over_size, checks, left_out)


def _log_incomplete(
    case_id: str,
    expected: set[tuple[str, int]],
    replays: Sequence[ReplayRecord],
    views: Sequence[PairView],
) -> None:
    """Say why a case is left out of the tables; the footer only counts such cases."""
    recorded = {(replay.config.alias, replay.sample) for _, replay in replays}
    pending = sum(view.state is ReportPairState.PENDING for view in views)
    _logger.warning(
        "case %s is not ranked: %d expected replays not recorded, %d pairs pending "
        "(a pair against the shipped code stays pending when no judgment of the case "
        "gives the shipped diff's hash)",
        case_id,
        len(expected - recorded),
        pending,
    )


def _ranked_cases(
    inputs: H2HInputs, comparable: Comparable
) -> tuple[dict[str, list[PairView]], dict[str, list[PairView]]]:
    """The pair views of the complete cases, and of the cases left out as incomplete."""
    replays = defaultdict[str, list[ReplayRecord]](list)
    for record in comparable.replays:
        replays[record[1].case_id].append(record)
    judgments = defaultdict[str, list[DiffJudgment]](list)
    for judgment in comparable.judgments:
        judgments[judgment.case_id].append(judgment)
    over_size = defaultdict[str, list[OverSizePair]](list)
    for pair in comparable.over_size:
        over_size[pair.case_id].append(pair)
    expected = expected_replays([config.alias for config in inputs.run.configs], inputs.run.samples)
    complete: dict[str, list[PairView]] = {}
    incomplete: dict[str, list[PairView]] = {}
    for case_id in sorted(inputs.cases):
        views = case_pair_views(
            inputs.cases[case_id],
            replays[case_id],
            judgments[case_id],
            over_size[case_id],
            inputs.read_diff,
        )
        done = case_complete(expected, replays[case_id], views)
        if not done:
            _log_incomplete(case_id, expected, replays[case_id], views)
        (complete if done else incomplete)[case_id] = views
    return complete, incomplete


def _measures(
    inputs: H2HInputs, comparable: Comparable, ranked: set[str], writers: Sequence[str]
) -> tuple[MeasureRow, ...]:
    replays = [record for record in comparable.replays if record[1].case_id in ranked]
    results: dict[str, GradeResult] = {
        replay_id: grade.result
        for replay_id, grade in comparable.grades.items()
        if grade.result is not None and grade.case_id in ranked
    }
    shipped = [
        grade.result
        for case_id, grade in comparable.reference_grades.items()
        if grade.result is not None and case_id in ranked
    ]
    rows = [writer_measures(writer, replays, results, inputs.read_snapshot) for writer in writers]
    return (*rows, shipped_measures(shipped, inputs.read_snapshot))


def build_h2h_report(inputs: H2HInputs) -> H2HReport:
    """The report of *inputs*' benchmark for its judge; see the module docstring."""
    comparable = select_comparable(inputs)
    complete, incomplete = _ranked_cases(inputs, comparable)
    writers = sorted(config.alias for config in inputs.run.configs)
    ranked_replays = [r for r in comparable.replays if r[1].case_id in complete]
    benchmark_id = inputs.run.benchmark_id
    return H2HReport(
        benchmark_id=benchmark_id,
        ranking=build_ranking(benchmark_id, [*writers, SHIPPED], complete),
        against_shipped=against_shipped(writers, complete),
        review_effect=review_effect(writers, complete, revisions_by_writer(ranked_replays)),
        measures=_measures(inputs, comparable, set(complete), writers),
        footer=build_footer(
            judge_alias=inputs.judge_alias,
            comparable=comparable,
            complete=complete,
            cases_total=len(inputs.cases),
            cases_incomplete=len(incomplete),
        ),
    )
