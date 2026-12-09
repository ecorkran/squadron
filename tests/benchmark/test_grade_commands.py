"""Lint and type commands come from the tree being measured, not from the case (slice 428 D9)."""

from __future__ import annotations

from pathlib import Path

from squadron.benchmark.python_grading import PythonGradingAdapter
from squadron.metrology.benchmark_models import GraderCommand, GraderCommandKind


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
