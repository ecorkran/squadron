"""The side measures beside the ranking (slice 428 D11): cost, turns, wall time, review findings,
snapshot, suite and new-test counts, edits, suppressions, lint and type totals, leak flags and
absences. A measure that was not taken is "not measured" (``n`` 0), never zero.

Pure: replays and grades in, one ``MeasureRow`` per contestant out.
"""

from __future__ import annotations

import math
from collections import Counter, defaultdict
from collections.abc import Callable, Iterable, Mapping, Sequence

from squadron.benchmark.h2h_report_models import SHIPPED, Mean, MeasureRow
from squadron.metrology.benchmark_replay_enums import AbsenceClass
from squadron.metrology.benchmark_replay_models import ImplementationReplay
from squadron.metrology.grade_models import GradeResult
from squadron.metrology.snapshot_models import CodeSnapshot, SnapshotMetric

SnapshotReader = Callable[[str], CodeSnapshot | None]
FUNCTIONS_OVER_LIMIT = "functions over limit"
FILE_LENGTH_P90 = "file length p90"
COMPLEXITY_P90 = "complexity p90"


def mean_of(values: Iterable[float | int | None]) -> Mean:
    """The mean of the values that were measured and how many there were."""
    measured = [value for value in values if value is not None]
    return Mean(n=len(measured), mean=math.fsum(measured) / len(measured) if measured else None)


def snapshot_values(snapshot: CodeSnapshot) -> dict[str, float]:
    """The snapshot's measures this report shows; a measure no language took is left out."""
    values: dict[str, float] = {}
    for language in snapshot.languages:
        for measurement in language.measurements:
            if measurement.absent is not None:
                continue
            match measurement.metric:
                # With no declared limit nothing was counted, and not measured is not zero.
                case SnapshotMetric.FUNCTION_LENGTH if measurement.limit is not None:
                    values[FUNCTIONS_OVER_LIMIT] = values.get(FUNCTIONS_OVER_LIMIT, 0) + len(
                        measurement.over_limit
                    )
                case SnapshotMetric.FILE_LENGTH if measurement.distribution is not None:
                    values[FILE_LENGTH_P90] = max(
                        values.get(FILE_LENGTH_P90, 0), measurement.distribution.p90
                    )
                case SnapshotMetric.CYCLOMATIC_COMPLEXITY if measurement.distribution is not None:
                    values[COMPLEXITY_P90] = max(
                        values.get(COMPLEXITY_P90, 0), measurement.distribution.p90
                    )
                case _:
                    continue
    return values


def _suppressions(result: GradeResult) -> int:
    counts = result.suppressions
    return counts.noqa_source + counts.noqa_test + counts.type_ignore_source + counts.type_ignore_test


def _grade_columns(results: Sequence[GradeResult], read: SnapshotReader) -> dict[str, object]:
    findings: Counter[str] = Counter()
    snapshot: dict[str, list[float]] = defaultdict(list)
    for result in results:
        for review in result.reviews:
            findings.update(review.severity_counts)
        taken = read(result.snapshot.sha256)
        for name, value in ({} if taken is None else snapshot_values(taken)).items():
            snapshot[name].append(value)
    return {
        "review_findings": dict(sorted(findings.items())),
        "graded": len(results),
        "suite_failed": mean_of(r.suite_failed for r in results),
        "suite_errors": mean_of(r.suite_errors for r in results),
        "new_tests_passed": mean_of(r.producer_new_passed for r in results),
        "new_tests_failed": mean_of(r.producer_new_failed for r in results),
        "test_edits": mean_of(r.test_edit_count for r in results),
        "config_edits": mean_of(r.config_edit_count for r in results),
        "suppressions": mean_of(_suppressions(r) for r in results),
        "lint_total": mean_of(r.lint_total for r in results),
        "type_total": mean_of(r.type_total for r in results),
        "snapshot": {name: mean_of(values) for name, values in sorted(snapshot.items())},
    }


def _replay_columns(replays: Sequence[ImplementationReplay]) -> dict[str, object]:
    costs = [replay.cost_usd for replay in replays if replay.cost_usd is not None]
    review_costs = [
        replay.review_loop.review_cost_usd
        for replay in replays
        if replay.review_loop is not None and replay.review_loop.review_cost_usd is not None
    ]
    total = math.fsum(costs)
    absences = Counter(replay.outcome.value for replay in replays if replay.absence is not None)
    return {
        "replays": len(replays),
        "cost": mean_of(costs),
        "cost_total": total if costs else None,
        "review_cost_share": math.fsum(review_costs) / total if total > 0 else None,
        "turns": mean_of(replay.turns for replay in replays),
        "wall_seconds": mean_of(replay.wall_seconds for replay in replays),
        "leak_flags": sum(replay.leak_flagged for replay in replays),
        "absences": dict(sorted(absences.items())),
        "forfeits": sum(replay.absence is AbsenceClass.CONFIG for replay in replays),
        "skips": sum(replay.absence is AbsenceClass.HARNESS for replay in replays),
    }


def writer_measures(
    writer: str,
    replays: Sequence[tuple[str, ImplementationReplay]],
    results: Mapping[str, GradeResult],
    read: SnapshotReader,
) -> MeasureRow:
    """A writer's measures over its replays (and their grades) in the ranked cases."""
    mine = [(rid, replay) for rid, replay in replays if replay.config.alias == writer]
    graded = [results[rid] for rid, _ in mine if rid in results]
    return MeasureRow.model_validate(
        {
            "contestant": writer,
            **_replay_columns([replay for _, replay in mine]),
            **_grade_columns(graded, read),
        }
    )


def shipped_measures(results: Sequence[GradeResult], read: SnapshotReader) -> MeasureRow:
    """The shipped code's measures: its grades only, since it has no replay."""
    return MeasureRow.model_validate(
        {"contestant": SHIPPED, **_replay_columns([]), **_grade_columns(results, read)}
    )
