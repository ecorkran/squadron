"""``sq review pr --post --inline --judge``: what a sorted review writes (390 D5-D7)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.recipes.pr_judge import JudgeRecord, judge_record_path
from squadron.review.models import ReviewFinding, Severity, Verdict
from squadron.review.pr_comment import PASS_FOR_ANOTHER_AUTHOR
from squadron.review.pr_markers import parse_reviewed_marker
from squadron.review.pr_unthreaded import ALREADY_POSTED_REASON, UNTHREADED_MARKER_PREFIX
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
    JUDGE_OPTIONS,
    NOTE,
    FakeReview,
    JudgeHarness,
    judged_diff,
    save_judged_review,
)
from tests.cli.pr_post_support import arm, resolve_script, runner_of
from tests.recipes.support import review_result

pytestmark = pytest.mark.usefixtures("pr_review_repo", "judge_harness")

BLOCKER = finding("loses data", "src/a.py:1")
WORTH_FIXING = finding("hides an error", "src/a.py:1", Severity.FAIL)
MINOR = finding("misnames a helper", "src/a.py:1")
WRONG = finding("claims a leak", "src/a.py:1", Severity.FAIL)


def _post(saved: Path) -> list[str]:
    options = ["--post", "--inline", *JUDGE_OPTIONS]
    return ["review", "pr", "83", "--from", str(saved), *options]


def _marker_verdict(summary: str) -> str | None:
    marker = parse_reviewed_marker(summary.split("\n")[-1])
    assert marker is not None
    return marker.verdict


def _unthreaded(summary: str) -> list[dict[str, object]]:
    _, _, block = summary.partition(UNTHREADED_MARKER_PREFIX)
    return json.loads(block.split("\n")[1]) if block else []


def test_one_finding_of_each_answer(
    cli_runner: CliRunner, patched_host: dict[str, object], judge_harness: JudgeHarness, tmp_path: Path
) -> None:
    saved = save_judged_review(tmp_path, BLOCKER, WORTH_FIXING, MINOR, WRONG)
    answers = ("BLOCK", "FIX", "SKIP", "DROP")
    text = "\n".join(f"F{n}: {answer} — reason {n}" for n, answer in enumerate(answers, 1))
    judge_harness.returns(review_result([], raw=text))
    arm_from(patched_host, *judged_diff(), *summary_write(), *review_write(), *summary_update())

    result = cli_runner.invoke(app, _post(saved))

    assert result.exit_code == 0, result.output
    summary = posted_summary(patched_host)
    assert "### Blocks merge\n\n- `F001` logic — loses data" in summary
    assert "### Worth fixing, does not block\n\n- `F002` logic — hides an error" in summary
    assert "### Skipped\n\n- `F003` misnames a helper (`src/a.py:1`) — reason 3" in summary
    bodies = [thread["body"] for thread in review_payload_of(patched_host)["comments"]]
    assert [body.split("\n")[1] for body in bodies] == [
        "**[blocks merge]** logic — loses data",
        "**[does not block]** logic — hides an error",
    ]
    assert "reason 1" in bodies[0] and "reason 2" in bodies[1]
    writes = "".join(call.stdin or "" for call in runner_of(patched_host).write_calls())
    assert "claims a leak" not in writes and "reason 4" not in writes
    assert "1 skipped" in result.stderr
    assert "## Squadron review — FAIL" in summary
    assert _marker_verdict(summary) == "FAIL"
    record = JudgeRecord.model_validate_json(judge_record_path(saved).read_bytes())
    assert record.verdict is Verdict.FAIL


def test_threads_of_an_earlier_post_are_left_alone(
    cli_runner: CliRunner, patched_host: dict[str, object], judge_harness: JudgeHarness, tmp_path: Path
) -> None:
    saved = save_judged_review(tmp_path, BLOCKER, MINOR)
    judge_harness.answers("BLOCK", "SKIP")
    threads = threads_page(
        thread_node(marked_body("loses data"), thread_id="PRRT_1"),
        thread_node(marked_body("misnames a helper"), thread_id="PRRT_2"),
    )
    holder = patched_host["script_holder"]
    holder["script"] = [  # type: ignore[index]
        *resolve_script()[:-1],
        *judged_diff(),
        *read_script(threads=threads, summaries=existing_summary()),
        *summary_update(),
    ]

    result = cli_runner.invoke(app, _post(saved))

    assert result.exit_code == 0, result.output
    assert review_calls(patched_host) == []
    calls = runner_of(patched_host).write_calls()
    assert not any("PRRT_" in f"{call.argv} {call.stdin}" for call in calls)
    summary = posted_summary(patched_host)
    assert "### Skipped\n\n- `F002` misnames a helper" in summary
    (listed,) = _unthreaded(summary)
    assert (listed["summary"], listed["reason"], listed["blocks"]) == (
        "loses data",
        ALREADY_POSTED_REASON,
        True,
    )


@pytest.mark.parametrize(
    ("answers", "verdict", "exit_code"),
    [(("BLOCK", "FIX"), "FAIL", 2), (("FIX", "FIX"), "PASS", 0), (("SKIP", "DROP"), "PASS", 0)],
    ids=["block", "only-fix", "nothing-acted-on"],
)
def test_every_verdict_of_a_new_review_agrees(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    judge_harness: JudgeHarness,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    answers: tuple[str, str],
    verdict: str,
    exit_code: int,
) -> None:
    review = FakeReview((BLOCKER, WORTH_FIXING))
    monkeypatch.setattr("squadron.cli.commands.review_pr._run_review_command", review)
    judge_harness.answers(*answers)
    threaded = any(answer in ("BLOCK", "FIX") for answer in answers)
    threads = [*review_write(), *summary_update()] if threaded else []
    arm(patched_host, *judged_diff(), *read_script(), *summary_write(), *threads)

    options = ["--no-tools", "--json", "--reviews-dir", str(tmp_path), "--post", "--inline"]
    result = cli_runner.invoke(app, ["review", "pr", "83", *options, *JUDGE_OPTIONS])

    assert result.exit_code == exit_code, result.output
    summary = posted_summary(patched_host)
    # The harness's pull request is another author's; the marker below keeps the word.
    shown = PASS_FOR_ANOTHER_AUTHOR if verdict == Verdict.PASS.value else verdict
    assert f"## Squadron review — {shown}" in summary
    assert _marker_verdict(summary) == verdict
    (saved,) = tmp_path.glob("pr-83-review.*")
    record = JudgeRecord.model_validate_json(judge_record_path(saved).read_bytes())
    assert record.verdict.value == verdict
    assert len(review_calls(patched_host)) == (1 if threaded else 0)


def test_with_nothing_to_judge_the_writes_are_those_without_judge(
    cli_runner: CliRunner, patched_host: dict[str, object], judge_harness: JudgeHarness, tmp_path: Path
) -> None:
    findings: tuple[ReviewFinding, ...] = (NOTE,)
    saved = save_judged_review(tmp_path, *findings)
    writes: list[list[str | None]] = []
    for judge in (JUDGE_OPTIONS, ()):
        arm_from(patched_host, *summary_write())
        command = ["review", "pr", "83", "--from", str(saved), "--post", "--inline", *judge]
        result = cli_runner.invoke(app, command)
        assert result.exit_code == 0, result.output
        writes.append([call.stdin for call in runner_of(patched_host).write_calls()])

    assert writes[0] == writes[1] != []
    assert judge_harness.call.calls == []
    assert not judge_record_path(saved).exists()
