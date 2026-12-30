"""Helpers shared by the ``sq benchmark`` commands."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
from typing import Annotated

import typer

from squadron.benchmark.case_repos import CaseRepos, ProjectIdOf, derive_project_id_value
from squadron.codehost.git_refs import GIT_QUERY_TIMEOUT_SECONDS
from squadron.core.process_runner import ProcessRunner
from squadron.metrology.benchmark_store import BenchmarkRecordStore
from squadron.metrology.errors import MetrologyStoreError
from squadron.metrology.store import MetrologyStore, resolve_store_dir

#: ``--repo``, once per project: the checkout each case's project is read from (slice 428 D12).
RepoOption = Annotated[
    list[Path] | None,
    typer.Option(
        "--repo", help="Repository holding a case project (repeatable; default: the current directory)."
    ),
]


def stderr_exit(message: str) -> typer.Exit:
    """Print an error to stderr and return the exit to raise: ``raise stderr_exit("...")``."""
    typer.echo(message, err=True)
    return typer.Exit(1)


def git_output(runner: ProcessRunner, repo_root: str, *args: str) -> str:
    """Stdout of ``git -C repo_root ARGS``, or a stderr exit with git's message."""
    result = runner.run(["git", "-C", repo_root, *args], cwd=None, timeout=GIT_QUERY_TIMEOUT_SECONDS)
    if result.returncode != 0:
        raise stderr_exit(f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout.strip()


def repo_root_for(runner: ProcessRunner, repo: Path | None) -> Path:
    """The git toplevel of *repo*, or of the current directory when ``None``."""
    start = str(repo if repo is not None else Path.cwd())
    return Path(git_output(runner, start, "rev-parse", "--show-toplevel"))


def case_repos_for(
    runner: ProcessRunner,
    repos: Sequence[Path] | None,
    project_id_of: ProjectIdOf = derive_project_id_value,
) -> CaseRepos:
    """The checkout map for the ``--repo`` paths given (the current directory when none)."""
    roots = [repo_root_for(runner, path) for path in (repos or [None])]
    return CaseRepos.from_paths(roots, project_id_of)


def open_store(command_dir: Path) -> BenchmarkRecordStore:
    """The benchmark record store configured for the command's directory, or a stderr exit."""
    try:
        return BenchmarkRecordStore(MetrologyStore(store_dir=resolve_store_dir(cwd=str(command_dir))))
    except MetrologyStoreError as exc:
        raise stderr_exit(str(exc)) from exc
