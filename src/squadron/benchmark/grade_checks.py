"""The test and measurement steps of a grade (slice 425 D1, D12; slice 428 D9).

Run after the tree is prepared (``grade_prepare``): the snapshot with its lint and type
totals, the restored test files, one run of the suite split into counts, and the suppressions
the subject added. Grading measures; nothing here decides a pass.
"""

from __future__ import annotations

import logging
from collections.abc import Sequence

from squadron.benchmark.adapter import (
    NodeOutcome,
    NodeResult,
    SuiteRunError,
    SuiteSelection,
)
from squadron.benchmark.grade_deps import absent
from squadron.benchmark.grade_run import GradeRun, run_git
from squadron.metrology.benchmark_models import GraderCommandKind
from squadron.metrology.grade_models import (
    DETAIL_MAX_CHARS,
    MAX_LISTED_ITEMS,
    GradeAbsence,
    SnapshotRef,
)
from squadron.metrology.snapshot_models import CodeSnapshot, Measurement, SnapshotMetric

_logger = logging.getLogger(__name__)

#: The snapshot metric each checking grader command is measured by.
CHECK_METRICS: dict[GraderCommandKind, SnapshotMetric] = {
    GraderCommandKind.LINT: SnapshotMetric.LINT_COUNT,
    GraderCommandKind.TYPECHECK: SnapshotMetric.TYPE_ERRORS,
}
#: Outcomes that count as a failure of a new test; skipped and xfailed do not.
FAILING_OUTCOMES = frozenset({NodeOutcome.FAILED, NodeOutcome.ERROR, NodeOutcome.NOT_RUN})
#: At most this many files are named in ``suite_error_detail``.
MAX_ERROR_FILES = 5


def _measurement(snapshot: CodeSnapshot, run: GradeRun, metric: SnapshotMetric) -> Measurement | None:
    for language in snapshot.languages:
        if language.language is run.adapter.language:
            return next((m for m in language.measurements if m.metric is metric), None)
    return None


def _check_total(run: GradeRun, snapshot: CodeSnapshot, kind: GraderCommandKind) -> int | None:
    """The sum of ``per_file`` for a check the case grades; ``None`` when not measured."""
    # The tree being measured says which checks it configures (slice 428 D9), not the case.
    commands = run.adapter.grader_commands(run.sandbox.tree)
    command = next((c for c in commands if c.kind is kind), None)
    if command is None:
        return None
    measurement = _measurement(snapshot, run, CHECK_METRICS[kind])
    if measurement is None or measurement.absent is not None or measurement.tool is None:
        return None
    if measurement.tool.name != command.argv[0]:
        raise absent(
            GradeAbsence.CHECK_TOOL_MISMATCH,
            f"the {kind.value} command runs {command.argv[0]} but the snapshot measured "
            f"with {measurement.tool.name}",
        )
    return sum(measurement.per_file.values())


def measure_and_store(run: GradeRun, commit_sha: str) -> tuple[SnapshotRef, int | None, int | None]:
    """Snapshot the tree as it is, store it, and total its lint and type counts (D12)."""
    deps = run.deps
    try:
        snapshot = deps.measure_snapshot(run.sandbox.tree, run.case, commit_sha)
    except Exception as exc:
        _logger.exception("snapshot of the graded tree failed")
        raise absent(GradeAbsence.SNAPSHOT_FAILED, f"{type(exc).__name__}: {exc}") from exc
    digest = deps.store.snapshots.put(snapshot.model_dump_json().encode("utf-8"))
    return (
        SnapshotRef(sha256=digest),
        _check_total(run, snapshot, GraderCommandKind.LINT),
        _check_total(run, snapshot, GraderCommandKind.TYPECHECK),
    )


def _committed_head(run: GradeRun, step: str) -> str:
    """The subject's commit; *step* names what needs it, for the error."""
    if run.head_sha is None:
        raise ValueError(f"{step} after the subject's diff is committed")
    return run.head_sha


def take_snapshot(run: GradeRun) -> None:
    """Measure the tree as the producer left it, under the start config, and store it (D12)."""
    head_sha = _committed_head(run, "the snapshot is taken")
    run.snapshot, run.lint_total, run.type_total = measure_and_store(run, head_sha)


def capped(items: Sequence[str]) -> tuple[tuple[str, ...], int]:
    """The first ``MAX_LISTED_ITEMS`` of *items* and the true count."""
    return tuple(items[:MAX_LISTED_ITEMS]), len(items)


def count_added_suppressions(run: GradeRun) -> None:
    """Count suppressions the subject added in ``start..HEAD``; they stay in the tree (D6)."""
    diff = run_git(
        run,
        ["diff", "--binary", run.case.start_sha, _committed_head(run, "suppressions are counted")],
        cwd=str(run.sandbox.tree),
        in_sandbox=True,
    )
    run.suppressions = run.adapter.count_suppressions(diff.encode("utf-8"))


def restore_tests(run: GradeRun) -> None:
    """Put the start commit's existing test files back, counting the edits (D6).

    Runs after the snapshot (which measures the producer's tree, test code included) and
    before the suite run, which must run the start commit's tests, not edited ones.
    """
    tree = run.sandbox.tree
    edits = run.adapter.test_side_edits(tree, run.start)
    run.adapter.restore_test_files(tree, run.start, edits)
    run.test_edits, run.test_edit_count = capped(edits)


def _file_of(node_id: str) -> str:
    """The test file of a node id; a collection error's id is the file path itself."""
    return node_id.split("::", 1)[0]


def _error_detail(errors: Sequence[NodeResult]) -> str | None:
    """Why tests errored: each file once with its exception type, cut to the record's cap."""
    reasons: dict[str, str] = {}
    for result in errors:
        reason = result.exception_type or (
            result.failure_kind.value if result.failure_kind else "error"
        )
        reasons.setdefault(_file_of(result.node_id), reason)
    if not reasons:
        return None
    listed = [f"{path}: {reason}" for path, reason in list(reasons.items())[:MAX_ERROR_FILES]]
    hidden = len(reasons) - len(listed)
    text = "; ".join(listed) + (f" (+{hidden} more files)" if hidden else "")
    return text[:DETAIL_MAX_CHARS]


def run_suite_counts(run: GradeRun) -> None:
    """Run the whole suite once and split its counts by whether the test file is the start's.

    Tests in files of the start commit count as ``suite_*`` (those files were restored, so
    they run as the start commit had them); tests in files the subject added count as
    ``producer_new_*``. A file that cannot be collected shows as errors, with the reason.
    A suite run that fails outright or times out is an absence, not a count.
    """
    try:
        suite = run.sandbox.run_suite(SuiteSelection.all_tests())
    except SuiteRunError as exc:
        raise absent(GradeAbsence.SUITE_ERROR, f"suite run: {exc}") from exc
    if suite.timed_out:
        raise absent(GradeAbsence.GRADER_TIMEOUT, "suite run: the suite hit its time limit")
    start_paths = frozenset(run.start.list_paths())
    existing = [r for r in suite.results if _file_of(r.node_id) in start_paths]
    added = [r for r in suite.results if _file_of(r.node_id) not in start_paths]
    run.suite_passed = sum(r.outcome is NodeOutcome.PASSED for r in existing)
    run.suite_failed = sum(r.outcome in (NodeOutcome.FAILED, NodeOutcome.NOT_RUN) for r in existing)
    errored = [r for r in existing if r.outcome is NodeOutcome.ERROR]
    run.suite_errors = len(errored)
    run.suite_error_detail = _error_detail(errored)
    run.producer_new_passed = sum(r.outcome is NodeOutcome.PASSED for r in added)
    run.producer_new_failed = sum(r.outcome in FAILING_OUTCOMES for r in added)
