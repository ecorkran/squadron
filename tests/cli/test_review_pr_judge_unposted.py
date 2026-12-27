"""``sq review pr --judge`` without ``--post``: sort, print and save, and write nothing (390 D1)."""

from __future__ import annotations

import json
import logging
from pathlib import Path

import pytest
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.config.manager import project_config_path
from squadron.recipes.pr_judge import JudgeRecord, judge_record_path
from squadron.review.default_reviewer import PR_JUDGE_MODEL
from squadron.review.models import ReviewFinding, Verdict
from tests.cli.pr_judge_support import (
    CONCERN,
    FAIL,
    JUDGE_ALIAS,
    JUDGE_OPTIONS,
    NOTE,
    FakeReview,
    JudgeHarness,
    judged_diff,
    save_judged_review,
)
from tests.cli.pr_post_support import resolve_script, runner_of
from tests.recipes.support import provider_error

pytestmark = pytest.mark.usefixtures("pr_review_repo", "judge_harness")


@pytest.fixture(autouse=True)
def review(monkeypatch: pytest.MonkeyPatch) -> FakeReview:
    fake = FakeReview()
    monkeypatch.setattr("squadron.cli.commands.review_pr._run_review_command", fake)
    return fake


@pytest.fixture
def out(tmp_path: Path) -> Path:
    return tmp_path / "saved"


def _new(out: Path, *extra: str) -> list[str]:
    return ["review", "pr", "83", "--no-tools", "--reviews-dir", str(out), *JUDGE_OPTIONS, *extra]


def _script(patched_host: dict[str, object], *, saved: bool = False) -> None:
    """Resolution and the judge's diff. Any read or write of the post step is unscripted."""
    holder = patched_host["script_holder"]
    script = resolve_script()[:-1] if saved else resolve_script()
    holder["script"] = [*script, *judged_diff()]  # type: ignore[index]


def test_a_new_review_is_sorted_printed_and_saved_with_no_host_write(
    cli_runner: CliRunner, patched_host: dict[str, object], judge_harness: JudgeHarness, out: Path
) -> None:
    judge_harness.answers("FIX", "SKIP")
    _script(patched_host)

    result = cli_runner.invoke(app, _new(out, "--json"))

    assert result.exit_code == 0, result.output
    assert "2 sorted: 0 block, 1 fix, 1 skip" in result.stderr
    assert "Verdict: PASS" in result.stderr
    (saved,) = out.glob("pr-83-review.*")
    record = JudgeRecord.model_validate_json(judge_record_path(saved).read_bytes())
    assert [d.answer.value for d in record.decisions] == ["FIX", "SKIP"]
    assert json.loads(saved.read_text())["verdict"] == "FAIL"
    assert runner_of(patched_host).write_calls() == []


def test_a_saved_review_is_sorted_and_a_block_exits_zero(
    cli_runner: CliRunner, patched_host: dict[str, object], judge_harness: JudgeHarness, tmp_path: Path
) -> None:
    saved = save_judged_review(tmp_path / "saved", FAIL, CONCERN, NOTE)
    before = saved.read_bytes()
    judge_harness.answers("BLOCK", "FIX")
    _script(patched_host, saved=True)

    result = cli_runner.invoke(app, ["review", "pr", "83", "--from", str(saved), *JUDGE_OPTIONS])

    assert result.exit_code == 0, result.output
    assert "Verdict: FAIL" in result.stderr
    record = JudgeRecord.model_validate_json(judge_record_path(saved).read_bytes())
    assert record.verdict is Verdict.FAIL
    assert saved.read_bytes() == before
    assert runner_of(patched_host).write_calls() == []


@pytest.mark.parametrize(
    ("options", "alias"),
    [(["--judge"], PR_JUDGE_MODEL), (JUDGE_OPTIONS, JUDGE_ALIAS)],
    ids=["default", "named"],
)
def test_the_judge_is_the_default_or_the_one_named(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    judge_harness: JudgeHarness,
    tmp_path: Path,
    options: list[str],
    alias: str,
) -> None:
    saved = save_judged_review(tmp_path / "saved", FAIL)
    judge_harness.answers("FIX")
    _script(patched_host, saved=True)

    result = cli_runner.invoke(app, ["review", "pr", "83", "--from", str(saved), *options])

    assert result.exit_code == 0, result.output
    assert judge_harness.call.aliases() == [alias]
    assert f"Judge ({alias}): 1 sorted" in result.stderr


def test_the_removed_config_key_is_warned_about_and_the_default_judges(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    judge_harness: JudgeHarness,
    pr_review_repo: Path,
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    saved = save_judged_review(tmp_path / "saved", FAIL)
    project_config_path(str(pr_review_repo)).write_text(f'"review.pr_judge_model" = "{JUDGE_ALIAS}"\n')
    judge_harness.answers("FIX")
    _script(patched_host, saved=True)

    with caplog.at_level(logging.WARNING):
        result = cli_runner.invoke(app, ["review", "pr", "83", "--from", str(saved), "--judge"])

    assert result.exit_code == 0, result.output
    assert "Unknown config key 'review.pr_judge_model'" in caplog.text
    assert judge_harness.call.aliases() == [PR_JUDGE_MODEL]


@pytest.mark.parametrize(
    ("answer", "complete", "exit_code"),
    [("BLOCK", True, 2), ("FIX", True, 0), ("DROP", False, 1)],
    ids=["block", "only-fix", "incomplete-with-nothing-left"],
)
def test_the_exit_code_follows_the_sorted_verdict(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    judge_harness: JudgeHarness,
    review: FakeReview,
    out: Path,
    monkeypatch: pytest.MonkeyPatch,
    answer: str,
    complete: bool,
    exit_code: int,
) -> None:
    monkeypatch.setattr("squadron.review.postable_review.review_complete", lambda _result: complete)
    review.findings = (CONCERN,)
    judge_harness.answers(answer)
    _script(patched_host)

    result = cli_runner.invoke(app, _new(out))

    assert result.exit_code == exit_code, result.output


@pytest.mark.parametrize("findings", [(FAIL, NOTE), (NOTE,)], ids=["sorted", "nothing-to-judge"])
def test_stdout_with_json_is_the_review_alone(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    judge_harness: JudgeHarness,
    review: FakeReview,
    out: Path,
    monkeypatch: pytest.MonkeyPatch,
    findings: tuple[ReviewFinding, ...],
) -> None:
    from squadron.cli.commands.review import display_result

    def _reviewed(*args: object, **kwargs: object) -> object:
        result = review("code", {"cwd": "."})
        display_result(result, "json", None, 0)
        return result

    monkeypatch.setattr("squadron.cli.commands.review_pr._run_review_command", _reviewed)
    review.findings = findings
    judge_harness.answers("BLOCK")
    _script(patched_host)

    result = cli_runner.invoke(app, _new(out, "--json"))

    assert json.loads(result.stdout)["findings"][0]["title"] == findings[0].title


def test_an_unsaved_review_prints_the_sort_and_warns(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    judge_harness: JudgeHarness,
    out: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    judge_harness.answers("FIX", "SKIP")
    _script(patched_host)

    with caplog.at_level(logging.WARNING):
        result = cli_runner.invoke(app, _new(out, "--no-save"))

    assert result.exit_code == 0, result.output
    assert "2 sorted" in result.stderr
    assert "Judge verdicts not saved" in caplog.text
    assert not out.exists()


def test_a_failed_judge_names_a_retry_that_does_not_post(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    judge_harness: JudgeHarness,
    out: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    judge_harness.returns(provider_error())
    _script(patched_host)

    with caplog.at_level(logging.WARNING):
        result = cli_runner.invoke(app, _new(out, "--json"))

    assert result.exit_code == 1, result.output
    (message,) = [r.getMessage() for r in caplog.records if "Judge failed" in r.getMessage()]
    (saved,) = out.glob("pr-83-review.*")
    assert f"--from {saved} --judge --judge-model {JUDGE_ALIAS}" in message
    assert "--post" not in message


@pytest.mark.parametrize("option", ["--inline", "--dry-run"])
def test_the_options_of_a_post_still_need_it(
    cli_runner: CliRunner, patched_host: dict[str, object], out: Path, option: str
) -> None:
    result = cli_runner.invoke(app, _new(out, option))

    assert result.exit_code == 1
    assert f"{option} requires --post" in result.output
    assert patched_host["runner"] is None


def test_from_with_neither_option_is_refused(
    cli_runner: CliRunner, patched_host: dict[str, object], tmp_path: Path
) -> None:
    saved = save_judged_review(tmp_path / "saved", FAIL)

    result = cli_runner.invoke(app, ["review", "pr", "83", "--from", str(saved)])

    assert result.exit_code == 1
    assert "--from requires --post or --judge" in " ".join(result.output.split())
    assert patched_host["runner"] is None
