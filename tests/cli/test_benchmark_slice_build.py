"""``sq benchmark slice-cases build`` (slices 426, 428): output, exits and options.

The git history is a fixture repository under ``tmp_path``; the store is a temp directory.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import typer
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.cli.commands import benchmark_common as common_module
from squadron.cli.commands import benchmark_slice as cli_module
from squadron.core.process_runner import ProcessResult
from tests.benchmark.slice_repos import SliceRepo, docs_only_slice, two_parent_landing
from tests.conftest import run_test_git

runner = CliRunner()


@pytest.fixture
def store_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    directory = tmp_path / "store"
    monkeypatch.setattr(common_module, "resolve_store_dir", lambda cwd: directory)
    return directory


def with_remote(built: SliceRepo) -> SliceRepo:
    """Give the fixture repo the remote that gives a project its stable identity."""
    run_test_git(built.repo, "remote", "add", "origin", "https://github.com/manta/fixture-repo.git")
    return built


def invoke(*repos: Path) -> Any:
    args = ["benchmark", "slice-cases", "build", "--set", "slices"]
    for repo in repos:
        args += ["--repo", str(repo)]
    return runner.invoke(app, args)


def test_a_fixture_repo_prints_its_slice_line_the_counts_and_the_case_set(
    tmp_path: Path, store_dir: Path
) -> None:
    built = with_remote(two_parent_landing(tmp_path / "repo"))

    result = invoke(built.repo)

    assert result.exit_code == 0, result.output
    assert f"slice {built.index}  case case-" in result.output
    assert "cases 1" in result.output
    assert "case set slices v1" in result.output


def test_a_rejected_slice_prints_its_reason_and_no_set_is_written(
    tmp_path: Path, store_dir: Path
) -> None:
    built = with_remote(docs_only_slice(tmp_path / "repo"))

    result = invoke(built.repo)

    assert result.exit_code == 0, result.output
    assert f"slice {built.index}  no_code_change" in result.output
    assert "case set" not in result.output


def test_a_git_failure_exits_1_with_the_named_error(
    tmp_path: Path, store_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    built = with_remote(two_parent_landing(tmp_path / "repo"))
    real_run = cli_module.SubprocessRunner.run

    def failing(self: object, argv: Any, **kwargs: Any) -> ProcessResult:
        if "ls-tree" in argv:
            return ProcessResult(
                argv=tuple(argv), returncode=128, stdout="", stderr="fatal: bad object"
            )
        return real_run(self, argv, **kwargs)  # type: ignore[arg-type]

    monkeypatch.setattr(cli_module.SubprocessRunner, "run", failing)

    result = invoke(built.repo)

    assert result.exit_code == 1
    assert "ls-tree" in result.output
    assert not store_dir.exists() or not list(store_dir.glob("**/caseset*"))


def test_help_lists_a_repeatable_repo_and_no_keep() -> None:
    command = (
        typer.main.get_command(app).commands["benchmark"].commands["slice-cases"].commands["build"]
    )  # type: ignore[attr-defined]
    options = {opt for param in command.params for opt in param.opts}
    repo = next(param for param in command.params if "--repo" in param.opts)

    assert options >= {"--set", "--repo"}
    assert "--keep" not in options
    assert repo.multiple is True
    assert runner.invoke(app, ["benchmark", "slice-cases", "build", "--help"]).exit_code == 0
