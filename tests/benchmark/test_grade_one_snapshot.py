"""``grade_one``: the suite counts and the snapshot (slice 425 Task 26, D1, D12; slice 428 D9)."""

from __future__ import annotations

import logging
from pathlib import Path

import pytest

from squadron.benchmark.adapter import (
    FailureKind,
    NodeOutcome,
    NodeResult,
    SuiteRun,
    SuiteRunError,
    SuiteSelection,
)
from squadron.benchmark.grade_checks import restore_tests, run_suite_counts, take_snapshot
from squadron.benchmark.grade_one import grade_one
from squadron.benchmark.grade_prepare import prepare_tree
from squadron.benchmark.grade_run import GradeRun
from squadron.benchmark.grade_snapshot import make_snapshot_measurer
from squadron.benchmark.python_grading import PythonGradingAdapter
from squadron.metrology.benchmark_models import BenchmarkCase, GraderCommand, GraderCommandKind
from squadron.metrology.benchmark_replay_enums import AbsenceClass
from squadron.metrology.grade_models import GradeAbsence
from squadron.metrology.grade_records import ImplementationGrade
from squadron.metrology.snapshot.registry import default_registry
from squadron.metrology.snapshot_models import CodeSnapshot, SnapshotMetric, ToolIdentity
from tests.benchmark.grade_support import (
    World,
    default_snapshot,
    edit_measurement,
    make_world,
    passing_suite,
    quiet_review,
)
from tests.benchmark.grading_fixtures import GradingRepo, build_variant, make_grading_case
from tests.metrology.snapshot.conftest import FakeToolRunner

SUITE = GraderCommand(kind=GraderCommandKind.SUITE, argv=("python", "-m", "pytest"))
LINT = GraderCommand(kind=GraderCommandKind.LINT, argv=("ruff", "check"))
TYPES = GraderCommand(kind=GraderCommandKind.TYPECHECK, argv=("pyright",))


def scripted_suite(results: tuple[NodeResult, ...], seen: list[SuiteSelection] | None = None):
    """A suite double reporting exactly *results*, recording each selection it was asked for."""

    def suite(selection: SuiteSelection) -> SuiteRun:
        if seen is not None:
            seen.append(selection)
        return SuiteRun(results=results)

    return suite


class FixedCommandsAdapter(PythonGradingAdapter):
    """The Python adapter reading the grader commands it was given, whatever the tree says."""

    def __init__(self, commands: tuple[GraderCommand, ...]) -> None:
        self._commands = commands

    def grader_commands(self, tree: Path) -> tuple[GraderCommand, ...]:
        return self._commands


def build(tmp_path: Path, repo: GradingRepo, **kwargs: object) -> tuple[World, bytes]:
    commands: tuple[GraderCommand, ...] = kwargs.pop("commands", (SUITE, LINT, TYPES))  # type: ignore[assignment]
    case = make_grading_case(repo)
    options: dict[str, object] = {
        "reviewer": quiet_review,
        "suites": passing_suite(),
        "case": case,
        "adapter": lambda: FixedCommandsAdapter(commands),
    }
    options.update(kwargs)
    world = make_world(tmp_path, repo, **options)  # type: ignore[arg-type]
    producer = build_variant(repo, "producer_a", tmp_path / "producer")
    return world, producer.diff()


def checks(world: World, diff: bytes) -> GradeRun:
    """The preparation, snapshot, test restore and suite steps on a replay, for inspection."""
    with world.factory(world.case) as sandbox:
        run = world.run(world.replay_target(diff), sandbox)
        prepare_tree(run)
        take_snapshot(run)
        restore_tests(run)
        run_suite_counts(run)
        return run


def assert_absent(
    record: object, absence: GradeAbsence, caplog: pytest.LogCaptureFixture, fragment: str = ""
) -> None:
    assert isinstance(record, ImplementationGrade)
    assert record.absence is absence
    assert record.absence_class is AbsenceClass.HARNESS
    assert any(r.levelno == logging.ERROR and fragment in r.getMessage() for r in caplog.records), [
        r.getMessage() for r in caplog.records
    ]


def node(node_id: str, outcome: NodeOutcome, **fields: object) -> NodeResult:
    return NodeResult(node_id=node_id, outcome=outcome, **fields)  # type: ignore[arg-type]


def test_a_replay_is_graded_with_no_reference_grade_stored(
    tmp_path: Path, grading_repo: GradingRepo
) -> None:
    """Grading no longer compares with a reference's baseline, so none has to exist first."""
    world, diff = build(tmp_path, grading_repo)
    record = grade_one(world.case, world.replay_target(diff), world.deps)
    assert isinstance(record, ImplementationGrade)
    assert record.absence is None
    assert record.result is not None


def test_the_suite_runs_once_whole_and_its_counts_split_by_the_start_trees_files(
    tmp_path: Path, grading_repo: GradingRepo
) -> None:
    seen: list[SuiteSelection] = []
    start_file = "tests/review/test_parts.py"
    results = (
        node(f"{start_file}::a", NodeOutcome.PASSED),
        node(f"{start_file}::b", NodeOutcome.PASSED),
        node(f"{start_file}::c", NodeOutcome.FAILED),
        node(f"{start_file}::d", NodeOutcome.ERROR),
        node(f"{start_file}::e", NodeOutcome.SKIPPED),
        node("tests/test_new.py::x", NodeOutcome.PASSED),
        node("tests/test_new.py::y", NodeOutcome.FAILED),
        node("tests/test_new.py::z", NodeOutcome.ERROR),
    )
    world, diff = build(tmp_path, grading_repo, suites=scripted_suite(results, seen))
    run = checks(world, diff)
    assert seen == [SuiteSelection.all_tests()]
    assert (run.suite_passed, run.suite_failed, run.suite_errors) == (2, 1, 1)
    assert (run.producer_new_passed, run.producer_new_failed) == (1, 2)


def test_a_suite_that_cannot_be_collected_is_counted_as_errors_with_the_reason(
    tmp_path: Path, grading_repo: GradingRepo
) -> None:
    start_file = "tests/review/test_parts.py"
    collection_error = node(
        start_file,
        NodeOutcome.ERROR,
        failure_kind=FailureKind.COLLECTION_ERROR,
        exception_type="SyntaxError",
    )
    world, diff = build(tmp_path, grading_repo, suites=scripted_suite((collection_error,)))
    run = checks(world, diff)
    assert (run.suite_passed, run.suite_failed, run.suite_errors) == (0, 0, 1)
    assert run.suite_error_detail == f"{start_file}: SyntaxError"
    record = grade_one(world.case, world.replay_target(diff), world.deps)
    assert isinstance(record, ImplementationGrade)
    assert record.result is not None
    assert record.result.suite_errors == 1
    assert record.result.suite_error_detail == f"{start_file}: SyntaxError"


def test_a_suite_with_no_errors_has_no_error_detail(tmp_path: Path, grading_repo: GradingRepo) -> None:
    world, diff = build(tmp_path, grading_repo)
    assert checks(world, diff).suite_error_detail is None


def test_lint_and_type_totals_sum_per_file(tmp_path: Path, grading_repo: GradingRepo) -> None:
    def measure(tree: Path, case: BenchmarkCase, head: str) -> CodeSnapshot:
        snapshot = default_snapshot(tree, case, head)
        snapshot = edit_measurement(
            snapshot, SnapshotMetric.LINT_COUNT, per_file={"a.py": 3, "b.py": 4}
        )
        return edit_measurement(snapshot, SnapshotMetric.TYPE_ERRORS, per_file={"a.py": 1, "b.py": 5})

    world, diff = build(tmp_path, grading_repo, measure=measure)
    run = checks(world, diff)
    assert (run.lint_total, run.type_total) == (7, 6)
    assert world.store.snapshots.get(run.snapshot.sha256)  # type: ignore[union-attr]


def test_a_case_without_a_type_command_leaves_type_total_none(
    tmp_path: Path, grading_repo: GradingRepo
) -> None:
    world, diff = build(tmp_path, grading_repo, commands=(SUITE, LINT))
    run = checks(world, diff)
    assert run.lint_total == 4
    assert run.type_total is None


def test_an_absent_lint_measurement_gives_none_not_zero(
    tmp_path: Path, grading_repo: GradingRepo
) -> None:
    from squadron.metrology.snapshot_models import AbsenceReason

    def measure(tree: Path, case: BenchmarkCase, head: str) -> CodeSnapshot:
        return edit_measurement(
            default_snapshot(tree, case, head),
            SnapshotMetric.LINT_COUNT,
            tool=None,
            rule_set=None,
            per_file={},
            absent=AbsenceReason.TOOL_FAILED,
            absent_detail="ruff did not run",
        )

    world, diff = build(tmp_path, grading_repo, measure=measure)
    assert checks(world, diff).lint_total is None


def test_a_tool_that_does_not_match_the_command_is_check_tool_mismatch(
    tmp_path: Path, grading_repo: GradingRepo, caplog: pytest.LogCaptureFixture
) -> None:
    def measure(tree: Path, case: BenchmarkCase, head: str) -> CodeSnapshot:
        wrong = ToolIdentity(name="flake8", version="7", counting="per finding")
        return edit_measurement(
            default_snapshot(tree, case, head), SnapshotMetric.LINT_COUNT, tool=wrong
        )

    world, diff = build(tmp_path, grading_repo, measure=measure)
    with caplog.at_level(logging.ERROR):
        record = grade_one(world.case, world.replay_target(diff), world.deps)
    assert_absent(record, GradeAbsence.CHECK_TOOL_MISMATCH, caplog, "flake8")


def test_a_raising_measurer_is_snapshot_failed(
    tmp_path: Path, grading_repo: GradingRepo, caplog: pytest.LogCaptureFixture
) -> None:
    def measure(tree: Path, case: BenchmarkCase, head: str) -> CodeSnapshot:
        raise RuntimeError("ruff crashed")

    world, diff = build(tmp_path, grading_repo, measure=measure)
    with caplog.at_level(logging.ERROR):
        record = grade_one(world.case, world.replay_target(diff), world.deps)
    assert_absent(record, GradeAbsence.SNAPSHOT_FAILED, caplog, "ruff crashed")


def test_a_suite_run_error_is_suite_error(
    tmp_path: Path, grading_repo: GradingRepo, caplog: pytest.LogCaptureFixture
) -> None:
    def suite(selection: SuiteSelection) -> SuiteRun:
        raise SuiteRunError("pytest produced no report")

    world, diff = build(tmp_path, grading_repo, suites=suite)
    with caplog.at_level(logging.ERROR):
        record = grade_one(world.case, world.replay_target(diff), world.deps)
    assert_absent(record, GradeAbsence.SUITE_ERROR, caplog, "no report")


def test_a_suite_timeout_is_grader_timeout(
    tmp_path: Path, grading_repo: GradingRepo, caplog: pytest.LogCaptureFixture
) -> None:
    def suite(selection: SuiteSelection) -> SuiteRun:
        return SuiteRun(results=(), timed_out=True)

    world, diff = build(tmp_path, grading_repo, suites=suite)
    with caplog.at_level(logging.ERROR):
        record = grade_one(world.case, world.replay_target(diff), world.deps)
    assert_absent(record, GradeAbsence.GRADER_TIMEOUT, caplog, "time limit")


class TestRealMeasurer:
    """``make_snapshot_measurer`` over a fixture tree, with a scripted tool runner."""

    @pytest.fixture(autouse=True)
    def only_git_on_path(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        import shutil

        git = shutil.which("git")
        assert git is not None
        bin_dir = tmp_path / "git-only-bin"
        bin_dir.mkdir()
        (bin_dir / "git").symlink_to(git)
        monkeypatch.setenv("PATH", str(bin_dir))

    def test_it_measures_the_tracked_files_for_the_cases_project(
        self, tmp_path: Path, grading_repo: GradingRepo
    ) -> None:
        world = make_world(tmp_path, grading_repo)
        measure = make_snapshot_measurer(default_registry(), FakeToolRunner())
        with world.factory(world.case) as sandbox:
            snapshot = measure(sandbox.tree, world.case, "d" * 40)
        assert snapshot.project_id == world.case.project_id
        assert snapshot.commit_sha == "d" * 40
        python = next(entry for entry in snapshot.languages if entry.language.value == "python")
        assert python.file_count == 2  # the two .py files tracked in the start tree
