"""``sq benchmark judge-check`` (slice 428 Task 30): refusals, resume, exits, wiring."""

from __future__ import annotations

import logging
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

import click
import pytest
import typer
from click.testing import Result
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.cli.commands.benchmark_judge_check import (
    JudgeCheckServices,
    make_judge_check_command,
)
from squadron.metrology.benchmark_store import BenchmarkRecordStore
from squadron.metrology.errors import MetrologyStoreError
from squadron.metrology.models import MetrologyRecord
from squadron.metrology.slice_case_store import SliceCaseRecordStore
from squadron.metrology.store import MetrologyStore
from tests.benchmark.slice_case_support import BENCHMARK_ID, judge_ref, judgment, reason

runner = CliRunner()
NOW = datetime(2026, 12, 8, tzinfo=UTC)


class Setup:
    def __init__(self, tmp_path: Path, *, pairs: int = 20, terminal: bool = True) -> None:
        self.metrology = MetrologyStore(store_dir=tmp_path / "store")
        self.store = SliceCaseRecordStore(BenchmarkRecordStore(self.metrology))
        for index in range(pairs):
            self.store.write_diff_judgment(
                judgment(a=f"implreplay-{index:04d}", first_reasons=(reason(),))
            )
        self.terminal = terminal
        self.prompts: list[str] = []
        self.answers: list[str | type[BaseException]] = []

    def ask(self, prompt: str) -> str:
        self.prompts.append(prompt)
        if not self.answers:
            raise EOFError
        answer = self.answers.pop(0)
        if isinstance(answer, str):
            return answer
        raise answer

    def services(self, _: Path) -> JudgeCheckServices:
        return JudgeCheckServices(
            slice_store=self.store,
            has_benchmark=lambda benchmark_id: benchmark_id == BENCHMARK_ID,
            clock=lambda: NOW,
            is_terminal=lambda: self.terminal,
            ask=self.ask,
        )

    def invoke(self, *args: str) -> Result:
        cli = typer.Typer()
        cli.command()(make_judge_check_command(self.services))  # one command: no subcommand name
        return runner.invoke(cli, list(args))


def answers_for_pairs(count: int) -> list[str | type[BaseException]]:
    """Reason true, reason matters, same pick: three keys per pair."""
    return ["y", "y", "y"] * count


def test_checks_the_sample_and_records_each_pair(tmp_path: Path) -> None:
    setup = Setup(tmp_path, pairs=4)
    setup.answers = answers_for_pairs(2)

    result = setup.invoke(BENCHMARK_ID, "--count", "2", "--seed", "1")

    assert result.exit_code == 0
    assert len(setup.store.judge_checks_for(BENCHMARK_ID)) == 2
    assert "Done: 2 checked" in result.output


def test_quit_after_five_then_rerun_continues_at_the_sixth(tmp_path: Path) -> None:
    setup = Setup(tmp_path, pairs=20)
    setup.answers = [*answers_for_pairs(5), "q"]
    first = setup.invoke(BENCHMARK_ID, "--count", "20", "--seed", "3")
    assert first.exit_code == 0
    assert len(setup.store.judge_checks_for(BENCHMARK_ID)) == 5

    setup.answers = answers_for_pairs(15)
    second = setup.invoke(BENCHMARK_ID, "--count", "20", "--seed", "3")

    assert second.exit_code == 0
    assert "--- Pair 1 of 15 ---" in second.output
    assert "5 already checked" in second.output
    assert len(setup.store.judge_checks_for(BENCHMARK_ID)) == 20


def test_fewer_judged_pairs_than_count_takes_all_and_says_so(tmp_path: Path) -> None:
    setup = Setup(tmp_path, pairs=3)
    setup.answers = answers_for_pairs(3)

    result = setup.invoke(BENCHMARK_ID, "--count", "20", "--seed", "1")

    assert "Only 3 judged pairs hold a pick; checking all 3." in result.output
    assert len(setup.store.judge_checks_for(BENCHMARK_ID)) == 3


def test_no_terminal_is_refused_before_any_pair_is_shown(tmp_path: Path) -> None:
    setup = Setup(tmp_path, terminal=False)

    result = setup.invoke(BENCHMARK_ID, "--count", "2", "--seed", "1")

    assert result.exit_code == 1
    assert "terminal" in result.output
    assert "--- Pair" not in result.output
    assert setup.prompts == []


@pytest.mark.parametrize("stop", [EOFError, KeyboardInterrupt])
def test_stop_mid_pair_keeps_earlier_pairs_and_exits_non_zero(
    tmp_path: Path, stop: type[BaseException]
) -> None:
    setup = Setup(tmp_path, pairs=4)
    setup.answers = [*answers_for_pairs(1), "y", stop]

    result = setup.invoke(BENCHMARK_ID, "--count", "3", "--seed", "1")

    assert result.exit_code == 1
    assert "not recorded" in result.output
    assert len(setup.store.judge_checks_for(BENCHMARK_ID)) == 1


def test_store_write_failure_logs_error_and_keeps_earlier_pairs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    setup = Setup(tmp_path, pairs=4)
    setup.answers = answers_for_pairs(3)
    real_write: Callable[[str, MetrologyRecord], None] = setup.metrology.write_record
    writes: list[str] = []

    def fail_second(record_id: str, record: MetrologyRecord) -> None:
        if record.judge_check is not None and writes:
            raise MetrologyStoreError("disk full")
        if record.judge_check is not None:
            writes.append(record_id)
        real_write(record_id, record)

    monkeypatch.setattr(setup.metrology, "write_record", fail_second)

    with caplog.at_level(logging.ERROR):
        result = setup.invoke(BENCHMARK_ID, "--count", "3", "--seed", "1")

    assert result.exit_code == 1
    assert any(record.levelno == logging.ERROR for record in caplog.records)
    assert len(setup.store.judge_checks_for(BENCHMARK_ID)) == 1


def test_two_judges_without_a_flag_is_refused_naming_both(tmp_path: Path) -> None:
    setup = Setup(tmp_path, pairs=2)
    setup.store.write_diff_judgment(judgment(judge=judge_ref(alias="other-judge")))

    refused = setup.invoke(BENCHMARK_ID, "--count", "2", "--seed", "1")
    assert refused.exit_code == 1
    assert "gpt-judge" in refused.output
    assert "other-judge" in refused.output
    assert setup.prompts == []

    setup.answers = answers_for_pairs(1)
    chosen = setup.invoke(BENCHMARK_ID, "--count", "1", "--seed", "1", "--judge-model", "other-judge")
    assert chosen.exit_code == 0


def test_unknown_benchmark_and_no_judgments_are_refused(tmp_path: Path) -> None:
    setup = Setup(tmp_path, pairs=0)

    assert setup.invoke("bench-missing", "--count", "1", "--seed", "1").exit_code == 1
    empty = setup.invoke(BENCHMARK_ID, "--count", "1", "--seed", "1")
    assert empty.exit_code == 1
    assert "no judgments" in empty.output


def test_command_is_mounted_beside_judge() -> None:
    result = runner.invoke(app, ["benchmark", "judge-check", "--help"])

    assert result.exit_code == 0
    # CI renders help in colour, which puts style codes inside an option name.
    plain = click.unstyle(result.output)
    assert "--count" in plain
    assert "--seed" in plain
    assert "--judge-model" in plain
