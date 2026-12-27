"""``sq review pr --post --judge --from FILE``: judge a saved review, then post it (389)."""

from __future__ import annotations

import json
import logging
from collections.abc import Sequence
from dataclasses import replace
from pathlib import Path

import pytest
from click.testing import Result
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.cli.commands import review_pr_judge
from squadron.codehost.worktree import WorktreeCreationError
from squadron.config.keys import REVIEW_PR_JUDGE_MODEL_KEY
from squadron.config.manager import unset_config
from squadron.core.process_runner import ProcessResult, ProcessTimedOutError
from squadron.recipes.pr_judge import JudgeRecord, judge_record_path
from squadron.review.coverage import COVERAGE_CATEGORY
from squadron.review.models import ReviewFinding, Severity
from tests.cli.pr_inline_support import (
    arm_from,
    existing_summary,
    finding,
    marked_body,
    posted_summary,
    read_script,
    review_calls,
    review_payload_of,
    review_write,
    summary_update,
    summary_write,
    thread_node,
    threads_page,
)
from tests.cli.pr_judge_support import (
    CHANGE,
    KEY_VARIABLE,
    JudgeHarness,
    configure_judge,
    judged_diff,
    save_judged_review,
)
from tests.cli.pr_post_support import HEAD_SHA, RECORD, fail, ok, resolve_script, runner_of
from tests.recipes.support import Scripted, decisions_text, provider_error, review_result

OTHER_SHA = "c" * 40

FAIL = finding("a fail", "src/a.py:1", Severity.FAIL)
CONCERN = finding("a false concern", "src/a.py:1")
ELSEWHERE = finding("a concern elsewhere", "src/other.py:5")
NOTE = finding("a note", "src/a.py:1", Severity.NOTE)
COVERAGE = ReviewFinding(
    severity=Severity.CONCERN,
    title="too little was read",
    description="Coverage.",
    category=COVERAGE_CATEGORY,
)


@pytest.fixture(autouse=True)
def _configured(pr_review_repo: Path, judge_harness: JudgeHarness) -> None:
    configure_judge(pr_review_repo)


def _save(tmp_path: Path, *findings: ReviewFinding, **kwargs: object) -> Path:
    return save_judged_review(tmp_path / "saved", *findings, **kwargs)  # type: ignore[arg-type]


def _args(path: Path, *extra: str) -> list[str]:
    return ["review", "pr", "83", "--post", "--from", str(path), *extra]


def _ids(saved: Path) -> dict[str, str]:
    return {f["summary"]: f["id"] for f in json.loads(saved.read_text())["structured_findings"]}


def _writes(patched_host: dict[str, object]) -> list[str | None]:
    return [call.stdin for call in runner_of(patched_host).write_calls()]


def _flat(result: Result) -> str:
    return " ".join(result.output.split())


def _record(saved: Path) -> JudgeRecord:
    return JudgeRecord.model_validate_json(judge_record_path(saved).read_bytes())


def test_a_dropped_finding_is_left_out_everywhere(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    judge_harness: JudgeHarness,
    tmp_path: Path,
) -> None:
    saved = _save(tmp_path, FAIL, CONCERN, ELSEWHERE, NOTE, COVERAGE)
    before = saved.read_bytes()
    judge_harness.answers("BLOCK", "DROP", "BLOCK")
    arm_from(patched_host, *judged_diff(), *summary_write(), *review_write(), *summary_update())

    result = cli_runner.invoke(app, _args(saved, "--inline", "--judge"))

    assert result.exit_code == 0, result.output
    assert len(judge_harness.call.calls) == 1
    sent = judge_harness.sent()
    assert "a fail" in sent and "a concern elsewhere" in sent
    assert "a note" not in sent and "too little was read" not in sent
    summary = posted_summary(patched_host)
    assert "a false concern" not in summary
    assert "a false concern" not in json.dumps(review_payload_of(patched_host))
    assert "_Posted 4 of 5 findings._" in summary
    assert "## Squadron review — FAIL" in summary
    assert "a note" in summary and "too little was read" in summary
    assert saved.read_bytes() == before
    assert [d.answer.value for d in _record(saved).decisions] == ["BLOCK", "DROP", "BLOCK"]


def test_with_drop_too_the_judge_sees_what_is_left(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    judge_harness: JudgeHarness,
    tmp_path: Path,
) -> None:
    saved = _save(tmp_path, FAIL, CONCERN, ELSEWHERE, NOTE, COVERAGE)
    judge_harness.answers("BLOCK", "DROP")
    arm_from(patched_host, *judged_diff(), *summary_write())

    result = cli_runner.invoke(app, _args(saved, "--judge", "--drop", _ids(saved)["a fail"]))

    assert result.exit_code == 0, result.output
    assert "a fail" not in judge_harness.sent()
    summary = posted_summary(patched_host)
    assert "_Posted 3 of 5 findings._" in summary
    assert "a fail" not in summary and "a concern elsewhere" not in summary


def test_everything_sent_dropped_leaves_a_pass_with_its_notes(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    judge_harness: JudgeHarness,
    tmp_path: Path,
) -> None:
    saved = _save(tmp_path, FAIL, CONCERN, NOTE)
    judge_harness.answers("DROP", "DROP")
    arm_from(patched_host, *judged_diff(), *summary_write())

    result = cli_runner.invoke(app, _args(saved, "--inline", "--judge"))

    assert result.exit_code == 0, result.output
    assert review_calls(patched_host) == []
    summary = posted_summary(patched_host)
    assert "## Squadron review — PASS" in summary
    assert "a note" in summary


def test_only_the_coverage_finding_gating_is_posted_without_a_call(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    judge_harness: JudgeHarness,
    tmp_path: Path,
) -> None:
    saved = _save(tmp_path, COVERAGE)
    arm_from(patched_host, *summary_write())

    result = cli_runner.invoke(app, _args(saved, "--judge"))

    assert result.exit_code == 0, result.output
    assert judge_harness.call.calls == [] and judge_harness.created == []
    assert "## Squadron review — CONCERNS" in posted_summary(patched_host)
    assert not judge_record_path(saved).exists()


def test_nothing_to_judge_writes_what_it_would_without_judge(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    judge_harness: JudgeHarness,
    tmp_path: Path,
) -> None:
    saved = _save(tmp_path, NOTE)
    arm_from(patched_host, *summary_write())
    assert cli_runner.invoke(app, _args(saved)).exit_code == 0
    plain = _writes(patched_host)

    arm_from(patched_host, *summary_write())
    judged = cli_runner.invoke(app, _args(saved, "--judge"))

    assert judged.exit_code == 0, judged.output
    assert _writes(patched_host) == plain
    assert judge_harness.call.calls == []
    assert not judge_record_path(saved).exists()


def test_a_dry_run_prints_what_dropping_the_same_ids_would(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    judge_harness: JudgeHarness,
    tmp_path: Path,
) -> None:
    saved = _save(tmp_path, FAIL, CONCERN, ELSEWHERE, NOTE)
    judge_harness.answers("BLOCK", "DROP", "BLOCK")
    arm_from(patched_host, *judged_diff())

    judged = cli_runner.invoke(app, _args(saved, "--judge", "--dry-run"))
    judged_writes = _writes(patched_host)
    arm_from(patched_host)
    dropped = cli_runner.invoke(
        app, _args(saved, "--drop", _ids(saved)["a false concern"], "--dry-run")
    )

    assert judged.exit_code == 0 and dropped.exit_code == 0, judged.output + dropped.output
    assert "## Squadron review" in judged.stdout
    assert judged.stdout == dropped.stdout
    assert judged_writes == []
    assert not judge_record_path(saved).exists()


def test_a_file_that_does_not_say_it_is_complete_is_refused_with_judge_only(
    cli_runner: CliRunner, patched_host: dict[str, object], tmp_path: Path
) -> None:
    saved = _save(tmp_path, CONCERN, complete=None)

    refused = cli_runner.invoke(app, _args(saved, "--judge"))

    assert refused.exit_code == 1, refused.output
    assert "sq review pr --json" in _flat(refused)
    assert patched_host["runner"] is None

    arm_from(patched_host, *summary_write())
    assert cli_runner.invoke(app, _args(saved)).exit_code == 0


@pytest.mark.parametrize("extra", [[], ["--inline"]], ids=["summary", "inline"])
def test_a_moved_head_is_refused_naming_both_shas(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    judge_harness: JudgeHarness,
    tmp_path: Path,
    extra: list[str],
) -> None:
    saved = _save(tmp_path, CONCERN, record=replace(RECORD, head_sha=OTHER_SHA))
    arm_from(patched_host)

    result = cli_runner.invoke(app, _args(saved, "--judge", *extra))

    assert result.exit_code == 1, result.output
    assert OTHER_SHA in _flat(result) and HEAD_SHA in _flat(result)
    assert "Run a new review" in _flat(result)
    assert judge_harness.call.calls == []
    assert _writes(patched_host) == []


def test_drop_and_judge_together_leave_the_dropped_id_out_of_the_record(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    judge_harness: JudgeHarness,
    tmp_path: Path,
) -> None:
    saved = _save(tmp_path, FAIL, CONCERN, ELSEWHERE)
    judge_harness.answers("FIX", "SKIP")
    arm_from(patched_host, *judged_diff(), *summary_write())
    before = saved.read_bytes()

    result = cli_runner.invoke(app, _args(saved, "--drop", "F003", "--judge"))

    assert result.exit_code == 0, result.output
    kept = {finding_id: summary for summary, finding_id in _ids(saved).items()}
    assert kept["F003"] not in judge_harness.sent()
    assert [d.id for d in _record(saved).decisions] == ["F001", "F002"]
    assert saved.read_bytes() == before


@pytest.mark.parametrize(
    ("diff", "worktree_error", "outcome"),
    [
        (fail(128, stderr="fatal: bad object"), None, None),
        (ProcessTimedOutError(("git", "diff"), 1.0), None, None),
        (ok(), None, None),
        (ok(CHANGE), WorktreeCreationError(Path("wt"), "no"), None),
        (ok(CHANGE), ProcessTimedOutError(("git", "worktree", "add"), 1.0), None),
        (ok(CHANGE), None, provider_error()),
        (ok(CHANGE), None, review_result([], raw=decisions_text(("F9", "BLOCK")))),
    ],
    ids=[
        "diff-fails",
        "diff-times-out",
        "diff-empty",
        "worktree-fails",
        "worktree-times-out",
        "provider-error",
        "unknown-ids-only",
    ],
)
def test_a_judge_that_cannot_answer_posts_nothing(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    judge_harness: JudgeHarness,
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
    diff: ProcessResult | Exception,
    worktree_error: Exception | None,
    outcome: Scripted | None,
) -> None:
    saved = _save(tmp_path, CONCERN)
    judge_harness.worktree_error = worktree_error
    if outcome is not None:
        judge_harness.returns(outcome)
    arm_from(patched_host, *judged_diff(diff), *summary_write())

    with caplog.at_level(logging.WARNING):
        result = cli_runner.invoke(app, _args(saved, "--judge"))

    assert result.exit_code == 1, result.output
    assert _writes(patched_host) == []
    (message,) = [r.getMessage() for r in caplog.records if "Judge failed" in r.getMessage()]
    assert str(saved) in message and "Nothing was posted" in message
    assert judge_harness.removed == judge_harness.created


def test_a_record_that_cannot_be_written_posts_nothing(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    judge_harness: JudgeHarness,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    def _fail(*_args: object, **_kwargs: object) -> None:
        raise OSError("disk full")

    saved = _save(tmp_path, CONCERN)
    judge_harness.answers("BLOCK")
    monkeypatch.setattr(review_pr_judge, "write_new_file", _fail)
    arm_from(patched_host, *judged_diff(), *summary_write())

    with caplog.at_level(logging.WARNING):
        result = cli_runner.invoke(app, _args(saved, "--judge"))

    assert result.exit_code == 1, result.output
    (message,) = [r.getMessage() for r in caplog.records if "Judge failed" in r.getMessage()]
    assert str(judge_record_path(saved)) in message and "disk full" in message
    assert f"{saved} is unchanged" in message
    assert _writes(patched_host) == []


def test_a_failed_summary_write_leaves_the_record(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    judge_harness: JudgeHarness,
    tmp_path: Path,
) -> None:
    saved = _save(tmp_path, FAIL, CONCERN)
    judge_harness.answers("BLOCK", "DROP")
    arm_from(patched_host, *judged_diff(), (["gh", "api", "-X", "POST"], fail(1, stderr="HTTP 500")))

    result = cli_runner.invoke(app, _args(saved, "--judge"))

    assert result.exit_code == 1, result.output
    assert [d.answer.value for d in _record(saved).decisions] == ["BLOCK", "DROP"]


def test_a_dropped_finding_with_an_open_thread_leaves_the_thread_alone(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    judge_harness: JudgeHarness,
    tmp_path: Path,
) -> None:
    saved = _save(tmp_path, CONCERN, NOTE)
    judge_harness.answers("DROP")
    threads = threads_page(thread_node(marked_body("a false concern")))
    holder = patched_host["script_holder"]
    holder["script"] = [  # type: ignore[index]
        *resolve_script()[:-1],
        *judged_diff(),
        *read_script(threads=threads, summaries=existing_summary()),
        *summary_update(),
    ]

    result = cli_runner.invoke(app, _args(saved, "--inline", "--judge"))

    assert result.exit_code == 0, result.output
    calls = runner_of(patched_host).write_calls()
    assert not any("PRRT_1" in f"{call.argv} {call.stdin}" for call in calls)
    assert review_calls(patched_host) == []
    assert "a false concern" not in posted_summary(patched_host)


@pytest.mark.parametrize(
    ("alias", "key_value", "extra"),
    [
        (None, "dummy", ["--post"]),
        ("no-such-alias", "dummy", ["--post"]),
        ("judge-lost", "dummy", ["--post"]),
        ("judge-blind", "dummy", ["--post"]),
        ("judge-ok", "", ["--post"]),
        ("judge-ok", "dummy", []),
    ],
    ids=["unset", "unknown", "no-profile", "no-tools", "empty-key", "no-post"],
)
def test_every_unusable_judge_is_refused_before_the_host_is_built(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    judge_harness: JudgeHarness,
    pr_review_repo: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    alias: str | None,
    key_value: str,
    extra: Sequence[str],
) -> None:
    if alias is None:
        unset_config(REVIEW_PR_JUDGE_MODEL_KEY, project=True, cwd=str(pr_review_repo))
    else:
        configure_judge(pr_review_repo, alias)
    monkeypatch.setenv(KEY_VARIABLE, key_value)
    saved = _save(tmp_path, CONCERN)

    result = cli_runner.invoke(app, ["review", "pr", "83", "--from", str(saved), "--judge", *extra])

    assert result.exit_code == 1, result.output
    assert patched_host["runner"] is None
    assert judge_harness.call.calls == []
