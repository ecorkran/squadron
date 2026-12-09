"""Lint and type commands come from the tree being measured, not from the case (slice 428 D9)."""

from __future__ import annotations

from pathlib import Path

from squadron.benchmark.python_grading import PythonGradingAdapter
from squadron.metrology.benchmark_models import GraderCommand, GraderCommandKind
from tests.benchmark.grade_support import make_world, quiet_review, seed_reference
from tests.benchmark.grading_fixtures import GradingRepo, build_variant, make_grading_case
from tests.benchmark.test_grade_one_snapshot import START_IDS, checks

SUITE_ONLY = (GraderCommand(kind=GraderCommandKind.SUITE, argv=("python", "-m", "pytest")),)


def _kinds(commands: tuple[GraderCommand, ...]) -> set[GraderCommandKind]:
    return {command.kind for command in commands}


def test_a_tree_configuring_ruff_and_pyright_is_measured_with_both(tmp_path: Path) -> None:
    (tmp_path / "pyproject.toml").write_text("[tool.ruff]\n[tool.pyright]\n", encoding="utf-8")

    commands = PythonGradingAdapter().grader_commands(tmp_path)

    assert _kinds(commands) == {
        GraderCommandKind.SUITE,
        GraderCommandKind.LINT,
        GraderCommandKind.TYPECHECK,
    }


def test_a_tree_configuring_neither_tool_is_measured_by_its_suite_only(tmp_path: Path) -> None:
    (tmp_path / "pyproject.toml").write_text("[project]\nname = 'x'\n", encoding="utf-8")

    assert _kinds(PythonGradingAdapter().grader_commands(tmp_path)) == {GraderCommandKind.SUITE}


def test_a_case_whose_stored_commands_differ_is_still_measured_with_the_trees(
    tmp_path: Path, grading_repo: GradingRepo
) -> None:
    # The case stores a suite command only; the fixture tree configures ruff and pyright.
    case = make_grading_case(grading_repo, grader_commands=SUITE_ONLY)
    world = make_world(
        tmp_path, grading_repo, reviewer=quiet_review, case=case, collect=lambda s, c: START_IDS
    )
    diff = build_variant(grading_repo, "producer_a", tmp_path / "producer").diff()
    seed_reference(world, START_IDS)

    run = checks(world, diff)

    assert run.lint_total is not None
    assert run.type_total is not None
