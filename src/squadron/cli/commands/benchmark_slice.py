"""``sq benchmark slice-cases build`` and ``sample`` (slices 426, 428); ``judge`` is in
``benchmark_judge.py``.

The build reads git only: no sandbox, no suite, no model call (slice 428 D1).
"""

from __future__ import annotations

from pathlib import Path
from typing import Annotated

import typer

from squadron.benchmark.build_errors import BuildHalted
from squadron.benchmark.case_repos import CaseReposError
from squadron.benchmark.slice_case_build import build_slice_cases
from squadron.benchmark.slice_case_sample import write_sample
from squadron.cli.commands.benchmark_common import RepoOption, open_store, repo_root_for, stderr_exit
from squadron.core.process_runner import SubprocessRunner
from squadron.metrology.errors import MetrologyIdentityError

slice_cases_app = typer.Typer(
    name="slice-cases",
    help="Build cases from a project's completed slices.",
    no_args_is_help=True,
)


@slice_cases_app.command("build")
def build_command(
    set_name: Annotated[str, typer.Option("--set", help="Name of the case set to write.")],
    repo: RepoOption = None,
) -> None:
    """Build a case for each completed slice of each repo, from git alone, and write the case set."""
    runner = SubprocessRunner()
    try:
        repos = [repo_root_for(runner, path) for path in (repo or [None])]
        build_slice_cases(repos, set_name, open_store(Path.cwd()), runner, typer.echo)
    except (BuildHalted, CaseReposError, MetrologyIdentityError) as exc:
        raise stderr_exit(f"Error: {exc}") from exc


@slice_cases_app.command("sample")
def sample_command(
    from_set: Annotated[str, typer.Option("--from", help="Case set to sample (latest version).")],
    set_name: Annotated[str, typer.Option("--set", help="Name of the case set to write.")],
    count: Annotated[int, typer.Option("--count", min=1, help="Number of cases to take.")],
    seed: Annotated[int, typer.Option("--seed", help="Seed that orders each project's cases.")],
    exclude: Annotated[
        list[str] | None,
        typer.Option("--exclude", help="Case id to leave out; repeat for more."),
    ] = None,
) -> None:
    """Write a sample of a case set, spread across its projects, as a new case set."""
    try:
        store = open_store(Path.cwd())
        write_sample(store, from_set, set_name, count, seed, typer.echo, exclude or ())
    except BuildHalted as exc:
        raise stderr_exit(f"Error: {exc}") from exc
