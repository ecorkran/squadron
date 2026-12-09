"""``sq benchmark judge-check`` (slice 428 D10): the PM checks a sample of the judge's reasons.

Built from a services factory, as ``judge`` is: tests substitute scripted input and a fake
terminal, so no key is read from a real keyboard.
"""

from __future__ import annotations

import sys
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Annotated

import typer

from squadron.benchmark.judge_check import (
    CheckResult,
    CheckStatus,
    check_id_of,
    is_pick,
    run_check,
    sample_pairs,
)
from squadron.cli.commands.benchmark_common import open_store, stderr_exit
from squadron.metrology.errors import MetrologyStoreError
from squadron.metrology.slice_case_models import DiffJudgment
from squadron.metrology.slice_case_store import SliceCaseRecordStore


@dataclass(frozen=True)
class JudgeCheckServices:
    slice_store: SliceCaseRecordStore
    #: Whether the benchmark exists in the store.
    has_benchmark: Callable[[str], bool]
    clock: Callable[[], datetime]
    #: Whether stdin is a terminal; the check is refused when it is not.
    is_terminal: Callable[[], bool]
    #: Read one answer after showing the prompt; raises ``EOFError`` when input is closed.
    ask: Callable[[str], str]


JudgeCheckServicesFactory = Callable[[Path], JudgeCheckServices]


def judge_check_deps(command_dir: Path) -> JudgeCheckServices:
    """The real collaborators of a check run from *command_dir*."""
    records = open_store(command_dir)
    return JudgeCheckServices(
        slice_store=SliceCaseRecordStore(records),
        has_benchmark=lambda benchmark_id: records.get_run(benchmark_id) is not None,
        clock=lambda: datetime.now(UTC),
        is_terminal=sys.stdin.isatty,
        ask=input,
    )


def _judgments_of_one_judge(
    services: JudgeCheckServices, benchmark_id: str, judge_model: str | None
) -> list[DiffJudgment]:
    """The benchmark's judgments by the chosen judge; refuses when the choice is open or empty."""
    if not services.has_benchmark(benchmark_id):
        raise stderr_exit(f"Error: no benchmark '{benchmark_id}' in the store")
    judgments = services.slice_store.diff_judgments_for(benchmark_id, judge_model)
    aliases = sorted({judgment.judge.alias for judgment in judgments})
    if not aliases:
        which = f" by judge '{judge_model}'" if judge_model else ""
        raise stderr_exit(
            f"Error: benchmark {benchmark_id} has no judgments{which}; run `sq benchmark judge` first"
        )
    if len(aliases) > 1:
        raise stderr_exit(
            f"Error: benchmark {benchmark_id} holds judgments by {' and '.join(aliases)}; "
            f"pass --judge-model to choose one"
        )
    return judgments


def _summary(result: CheckResult, drawn: int, already: int) -> tuple[str, int]:
    """The closing line and the exit code."""
    counts = f"{result.checked} checked, {result.skipped} skipped, {already} already checked"
    match result.status:
        case CheckStatus.DONE:
            return f"Done: {counts} (of {drawn + already} sampled).", 0
        case CheckStatus.QUIT:
            return f"Stopped: {counts}. Rerun with the same --seed to continue.", 0
        case CheckStatus.INTERRUPTED:
            return (
                f"Input closed or interrupted; the pair in hand was not recorded. {counts}. "
                f"Rerun with the same --seed to continue.",
                1,
            )


def _execute(
    services: JudgeCheckServices, benchmark_id: str, count: int, seed: int, judge_model: str | None
) -> int:
    judgments = _judgments_of_one_judge(services, benchmark_id, judge_model)
    alias = judgments[0].judge.alias
    checked_ids = {
        check.record_id for check in services.slice_store.judge_checks_for(benchmark_id, alias)
    }
    eligible = sum(1 for judgment in judgments if is_pick(judgment))
    if eligible < count:
        typer.echo(f"Only {eligible} judged pairs hold a pick; checking all {eligible}.")
    drawn = sample_pairs(judgments, count, seed, ())
    pairs = [judgment for judgment in drawn if check_id_of(judgment) not in checked_ids]
    result = run_check(
        pairs,
        ask=services.ask,
        say=typer.echo,
        save=services.slice_store.write_judge_check,
        clock=services.clock,
    )
    line, code = _summary(result, len(pairs), len(drawn) - len(pairs))
    typer.echo(line, err=code != 0)
    return code


def make_judge_check_command(services_factory: JudgeCheckServicesFactory) -> Callable[..., None]:
    """The ``judge-check`` command, with *services_factory* as its collaborators."""

    def judge_check_command(
        benchmark_id: Annotated[
            str, typer.Argument(help="The benchmark whose judgments to check (bench-…).")
        ],
        count: Annotated[int, typer.Option("--count", min=1, help="How many pairs to draw.")],
        seed: Annotated[
            int, typer.Option("--seed", help="Seed of the draw; the same seed continues a sample.")
        ],
        judge_model: Annotated[
            str | None,
            typer.Option("--judge-model", help="Alias of the judge; needed when two judges judged."),
        ] = None,
    ) -> None:
        """Check a sample of the judge's picks by reading its quoted reasons."""
        services = services_factory(Path.cwd())
        if not services.is_terminal():
            raise stderr_exit("Error: judge-check needs a terminal on stdin to ask its questions")
        try:
            code = _execute(services, benchmark_id, count, seed, judge_model)
        except MetrologyStoreError as exc:
            # The store logged the failure at ERROR; the pairs saved before it are kept.
            raise stderr_exit(f"Error: {exc}") from exc
        if code != 0:
            raise typer.Exit(code)

    return judge_check_command


judge_check_command = make_judge_check_command(judge_check_deps)
