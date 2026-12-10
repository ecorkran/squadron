"""``sq benchmark public-cases``: import and show borrowed public cases (slice 429 D3).

Both commands take one seam, ``services_factory``: production passes
``build_public_cases_services``; tests pass a factory of doubles, so no test pulls an image or
runs the harness.
"""

from __future__ import annotations

import os
import time
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from functools import partial
from pathlib import Path
from typing import Annotated, Any

import typer

from squadron.benchmark import public_harness
from squadron.benchmark.bench_plan import BenchmarkRefusal
from squadron.benchmark.container_sandbox import ContainerSandbox
from squadron.benchmark.public_import import DockerDiskFullError, PublicImportDeps
from squadron.benchmark.public_import_set import PublicImportError, import_cases
from squadron.benchmark.sandbox import benchmark_root, generate_sandbox_id, sweep_benchmark_orphans
from squadron.cli.commands.benchmark_common import open_store, repo_root_for, stderr_exit
from squadron.config.keys import (
    BENCHMARK_INSTALL_TIMEOUT_KEY,
    BENCHMARK_PUBLIC_PULL_TIMEOUT_KEY,
    BENCHMARK_SUITE_TIMEOUT_KEY,
)
from squadron.config.manager import get_positive_int_config
from squadron.core.process_runner import SubprocessRunner
from squadron.metrology.benchmark_models import CaseKind
from squadron.metrology.errors import MetrologyStoreError
from squadron.metrology.public_case_store import PublicCaseRecordStore

public_cases_app = typer.Typer(
    name="public-cases",
    help="Import borrowed public cases (SWE-bench Verified) and show them.",
    no_args_is_help=True,
)


@dataclass(frozen=True)
class PublicCasesServices:
    """What the two commands use: the import's collaborators, and the stores ``show`` reads."""

    deps: PublicImportDeps
    store: PublicCaseRecordStore


ServicesFactory = Callable[[Path], PublicCasesServices]

#: Failures reported as ``Error: <message>`` with exit 1, not a traceback.
_REFUSED_ERRORS = (
    BenchmarkRefusal,
    DockerDiskFullError,
    PublicImportError,
    public_harness.PublicHarnessError,
    public_harness.PublicRowError,
    MetrologyStoreError,
    ValueError,
)


def build_public_cases_services(repo_root: Path) -> PublicCasesServices:
    """The real collaborators; a bad timeout setting raises ``ValueError`` naming it."""
    runner = SubprocessRunner()
    install_s = get_positive_int_config(BENCHMARK_INSTALL_TIMEOUT_KEY, cwd=str(repo_root))
    suite_s = get_positive_int_config(BENCHMARK_SUITE_TIMEOUT_KEY, cwd=str(repo_root))
    pull_s = get_positive_int_config(BENCHMARK_PUBLIC_PULL_TIMEOUT_KEY, cwd=str(repo_root))
    records = open_store(Path.cwd())
    store = PublicCaseRecordStore(records)

    def sandbox(row: Mapping[str, Any]) -> ContainerSandbox:
        return ContainerSandbox(
            case_row=row,
            image_ref=public_harness.image_reference(row),
            sandbox_id=generate_sandbox_id(),
            runner=runner,
            harness_env=dict(os.environ),
            install_timeout_s=install_s,
            suite_timeout_s=suite_s,
        )

    deps = PublicImportDeps(
        runner=runner,
        store=store,
        records=records,
        export=public_harness.export_rows,
        evaluate=public_harness.evaluate,
        read_reports=public_harness.read_reports,
        sandbox_factory=sandbox,
        sweep=partial(sweep_benchmark_orphans, containers=True),
        root=benchmark_root(),
        pull_timeout_s=pull_s,
        suite_timeout_s=suite_s,
        clock=lambda: datetime.now(UTC),
        timer=time.monotonic,
        report=typer.echo,
    )
    return PublicCasesServices(deps=deps, store=store)


def _services(factory: ServicesFactory) -> PublicCasesServices:
    repo_root = repo_root_for(SubprocessRunner(), None)
    try:
        return factory(repo_root)
    except _REFUSED_ERRORS as exc:
        raise stderr_exit(str(exc)) from exc


def make_import_command(services_factory: ServicesFactory) -> Callable[..., None]:
    def import_command(
        set_name: Annotated[str, typer.Option("--set", help="Name of the case set to write.")],
        count: Annotated[int, typer.Option("--count", min=1, help="Number of qualified cases wanted.")],
        seed: Annotated[int, typer.Option("--seed", help="Seed of the candidate order.")],
        repos: Annotated[
            list[str] | None,
            typer.Option("--repo", help="Only this OWNER/NAME repository (repeatable)."),
        ] = None,
    ) -> None:
        """Qualify a seeded sample of SWE-bench Verified and write the case set (no model calls)."""
        services = _services(services_factory)
        try:
            public_harness.preflight(services.deps.runner)
            imported = import_cases(set_name, count, seed, repos or [], services.deps)
        except _REFUSED_ERRORS as exc:
            raise stderr_exit(str(exc)) from exc
        written = services.deps.records.get_case_set(set_name)
        if written is not None:
            typer.echo(f"case set {written.name} v{written.version}")
        for item in imported:
            typer.echo(f"{item.case_id}  {item.instance_id}")

    return import_command


def make_show_command(services_factory: ServicesFactory) -> Callable[..., None]:
    def show_command(
        case_id: Annotated[str, typer.Argument(help="A public case id.")],
    ) -> None:
        """Print a public case: repository, start commit, image, issue text and test lists."""
        services = _services(services_factory)
        try:
            lines = _show_lines(case_id, services)
        except _REFUSED_ERRORS as exc:
            raise stderr_exit(str(exc)) from exc
        for line in lines:
            typer.echo(line)

    return show_command


def _show_lines(case_id: str, services: PublicCasesServices) -> list[str]:
    case = services.deps.records.get_case(case_id)
    if case is None:
        raise BenchmarkRefusal(f"no case {case_id}")
    if case.kind is not CaseKind.PUBLIC:
        raise BenchmarkRefusal(f"case {case_id} is a {case.kind.value} case, not a public one")
    row = services.store.row(case.reference_sha)
    qualified = services.store.qualifications_for_case(case_id)
    lines = [
        f"case {case.case_id}",
        f"instance: {public_harness.instance_id(row)}",
        f"repository: {public_harness.repository(row)}",
        f"start commit: {case.start_sha}",
        f"image: {public_harness.image_reference(row)}",
    ]
    if qualified:
        record = qualified[0]
        lines += [
            f"image id: {record.image_id}",
            f"distribution: {record.distribution_name}",
            f"dataset revision: {record.dataset_revision}",
            f"harness: {record.harness_version}",
        ]
    else:
        lines.append("qualification: none recorded")
    lines += ["issue:", public_harness.issue_text(row)]
    for title, names in (
        (public_harness.ROW_FAIL_TO_PASS, public_harness.fail_to_pass(row)),
        (public_harness.ROW_PASS_TO_PASS, public_harness.pass_to_pass(row)),
    ):
        lines.append(f"{title} ({len(names)}):")
        lines += [f"  {name}" for name in names]
    return lines


public_cases_app.command("import")(make_import_command(build_public_cases_services))
public_cases_app.command("show")(make_show_command(build_public_cases_services))
