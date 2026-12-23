"""``sq review pr --post --inline``: the plan, the summary body, the dry run (387 D1-D3, D11, D12, D15).

The scripted repository's diff adds ``src/a.py:1`` and nothing else.
"""

from __future__ import annotations

import json
import logging
from collections.abc import Callable
from pathlib import Path
from unittest.mock import patch

import pytest
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.review.models import ReviewFinding, ReviewResult, Severity, Verdict
from squadron.review.postable_review import PostableReview
from squadron.review.pr_comment import HOST_COMMENT_MAX_CHARS, compose_summary
from squadron.review.pr_markers import REVIEWED_MARKER_PREFIX, parse_reviewed_marker
from squadron.review.pr_unthreaded import UNTHREADED_MARKER_PREFIX
from tests.cli.pr_post_support import (
    HEAD_SHA,
    PARITY_BASE,
    RECORD,
    arm,
    comments_page,
    fail,
    fixture,
    ok,
    post_result,
    pr_resolve_payload,
    runner_of,
    stub_review_result,
)

SetResult = Callable[..., ReviewResult]
INLINE_ARGS = [*PARITY_BASE, "--post", "--inline"]
CHANGED_LINES = "squadron.cli.commands.review_pr_inline.compute_changed_lines"


@pytest.fixture(autouse=True)
def _hermetic_pr_repo(pr_review_repo: Path) -> None:
    """Range resolution is real git; never read the surrounding checkout's refs."""


@pytest.fixture
def set_result(monkeypatch: pytest.MonkeyPatch) -> SetResult:
    """Replace the review call with a result carrying the given findings."""

    def _set(*findings: ReviewFinding) -> ReviewResult:
        verdict = Verdict.CONCERNS if findings else Verdict.PASS
        result = stub_review_result(verdict=verdict, findings=list(findings))

        def _fake(*_args: object, **_kwargs: object) -> ReviewResult:
            return result

        monkeypatch.setattr("squadron.cli.commands.review_pr._run_review_command", _fake)
        return result

    return _set


def finding(
    title: str,
    location: str | None,
    severity: Severity = Severity.CONCERN,
    description: str = "Because.",
) -> ReviewFinding:
    return ReviewFinding(
        severity=severity,
        title=title,
        description=description,
        category="logic",
        location=location,
    )


def read_script() -> list[tuple[list[str], object]]:
    """The four reads after resolution; the second graphql is the live head, the third threads."""
    return [
        (["gh", "api", "user"], ok(fixture("user.json"))),
        (["gh", "api", "--paginate"], ok(comments_page())),
        (["gh", "api", "graphql"], ok(pr_resolve_payload())),
        (["gh", "api", "graphql"], ok(fixture("pr83-reviewthreads.json"))),
    ]


def write_script() -> list[tuple[list[str], object]]:
    return [
        (["gh", "api", "-X", "POST"], ok(post_result({"id": 1, "html_url": "https://example/c1"}))),
    ]


def arm_reads(patched_host: dict[str, object], *tail: tuple[list[str], object]) -> None:
    arm(patched_host, *read_script(), *tail)  # type: ignore[arg-type]


def posted_summary(patched_host: dict[str, object]) -> str:
    calls = [
        c for c in runner_of(patched_host).write_calls() if "issues/83/comments" in " ".join(c.argv)
    ]
    assert calls, "no summary write recorded"
    return json.loads(calls[0].stdin or "{}")["body"]


def test_summary_only_findings_post_one_summary_and_count_their_reasons(
    cli_runner: CliRunner, patched_host: dict[str, object], set_result: SetResult
) -> None:
    set_result(
        finding("elsewhere", "src/other.py:5"),
        finding("observation", "src/a.py:1", Severity.NOTE),
    )
    arm_reads(patched_host, *write_script())
    result = cli_runner.invoke(app, INLINE_ARGS)

    assert result.exit_code == 0, result.output
    assert "0 posted, 0 already on the pull request, 2 in the summary only" in result.output
    assert "(1 outside-diff, 1 note)" in result.output
    body = posted_summary(patched_host)
    lines = body.split("\n")
    start = next(i for i, line in enumerate(lines) if line.startswith(UNTHREADED_MARKER_PREFIX))
    items = json.loads(lines[start + 1])
    assert [(i["summary"], i["reason"]) for i in items] == [("elsewhere", "outside-diff")]
    assert lines[start + 2] == "-->"
    assert len(runner_of(patched_host).write_calls()) == 1


def test_no_unthreaded_concern_means_no_hidden_block(
    cli_runner: CliRunner, patched_host: dict[str, object], set_result: SetResult
) -> None:
    set_result(finding("observation", "src/a.py:1", Severity.NOTE))
    arm_reads(patched_host, *write_script())
    assert cli_runner.invoke(app, INLINE_ARGS).exit_code == 0
    assert UNTHREADED_MARKER_PREFIX not in posted_summary(patched_host)


def test_last_line_is_the_reviewed_marker_and_discovery_still_matches(
    cli_runner: CliRunner, patched_host: dict[str, object], set_result: SetResult
) -> None:
    set_result()
    arm_reads(patched_host, *write_script())
    assert cli_runner.invoke(app, INLINE_ARGS).exit_code == 0
    body = posted_summary(patched_host)
    parsed = parse_reviewed_marker(body.split("\n")[-1])
    assert parsed is not None
    assert (parsed.pr_key, parsed.sha) == (RECORD.key, HEAD_SHA)
    assert f"{REVIEWED_MARKER_PREFIX} {RECORD.key} " in body


def test_the_unthreaded_block_obeys_the_host_limit_and_keeps_the_visible_list_whole(
    cli_runner: CliRunner, patched_host: dict[str, object], set_result: SetResult
) -> None:
    long_text = "x" * 600
    findings = [
        finding(f"concern {i}", f"src/other{i}.py:1", description=long_text) for i in range(120)
    ]
    findings.insert(60, finding("a fail", "src/gone.py:1", Severity.FAIL, long_text))
    result = set_result(*findings)
    arm_reads(patched_host, *write_script())
    assert cli_runner.invoke(app, INLINE_ARGS).exit_code == 0

    body = posted_summary(patched_host)
    visible = compose_summary(
        PostableReview.from_result(result, HEAD_SHA), RECORD, live_head_sha=HEAD_SHA
    )
    assert len(body) <= HOST_COMMENT_MAX_CHARS
    assert body.startswith(visible)
    lines = body.split("\n")
    start = next(i for i, line in enumerate(lines) if line.startswith(UNTHREADED_MARKER_PREFIX))
    items = json.loads(lines[start + 1])
    assert items[0]["summary"] == "a fail"
    omitted = int(lines[start].rsplit("omitted=", 1)[1])
    assert omitted == 121 - len(items) and omitted > 0


def test_visible_text_too_long_for_the_empty_block_refuses_with_no_write(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    set_result: SetResult,
    caplog: pytest.LogCaptureFixture,
) -> None:
    set_result(finding("elsewhere", "src/other.py:5"))
    arm_reads(patched_host, *write_script())
    with (
        patch("squadron.cli.commands.review_pr_inline.HOST_COMMENT_MAX_CHARS", 300),
        caplog.at_level(logging.WARNING),
    ):
        result = cli_runner.invoke(app, INLINE_ARGS)
    assert result.exit_code == 1
    assert runner_of(patched_host).write_calls() == []
    assert any("unthreaded" in r.getMessage() for r in caplog.records if r.levelno >= logging.WARNING)


def test_dry_run_writes_nothing_and_prints_the_summary_then_the_counts(
    cli_runner: CliRunner, patched_host: dict[str, object], set_result: SetResult
) -> None:
    set_result(finding("elsewhere", "src/other.py:5"))
    arm_reads(patched_host)
    result = cli_runner.invoke(app, [*INLINE_ARGS, "--dry-run"])
    assert result.exit_code == 0, result.output
    assert runner_of(patched_host).write_calls() == []
    assert "would create" in result.output
    assert "Threads: 0 would be posted" in result.output
    assert result.stdout.startswith("<!-- squadron-review:")


def test_changed_lines_unreadable_exits_one_with_a_warning_and_no_write(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    set_result: SetResult,
    caplog: pytest.LogCaptureFixture,
) -> None:
    set_result(finding("x", "src/a.py:1"))
    arm_reads(patched_host, *write_script())
    with patch(CHANGED_LINES, return_value=None), caplog.at_level(logging.WARNING):
        result = cli_runner.invoke(app, INLINE_ARGS)
    assert result.exit_code == 1
    assert runner_of(patched_host).write_calls() == []
    assert any("changed lines" in r.getMessage() for r in caplog.records)


_READS = ["identity", "discovery", "head", "threads"]


@pytest.mark.parametrize("failing", range(4), ids=_READS)
def test_each_read_failing_exits_one_with_no_write_and_a_warning(
    failing: int,
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    set_result: SetResult,
    caplog: pytest.LogCaptureFixture,
) -> None:
    set_result(finding("x", "src/a.py:1"))
    reads = read_script()
    reads[failing] = (reads[failing][0], fail(1, stderr="host unreachable"))
    arm(patched_host, *reads, *write_script())  # type: ignore[arg-type]
    with caplog.at_level(logging.WARNING):
        result = cli_runner.invoke(app, INLINE_ARGS)
    assert result.exit_code == 1
    assert runner_of(patched_host).write_calls() == []
    assert any(r.levelno >= logging.WARNING for r in caplog.records)


def test_inline_without_post_exits_one_with_zero_runner_calls(
    cli_runner: CliRunner, patched_host: dict[str, object], set_result: SetResult
) -> None:
    set_result()
    arm(patched_host)
    result = cli_runner.invoke(app, [*PARITY_BASE, "--inline"])
    assert result.exit_code == 1
    assert "--inline requires --post" in result.output
    assert patched_host["runner"] is None, "the host was built, so a call could have been made"


def test_a_truncated_thread_listing_exits_one_with_no_write(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    set_result: SetResult,
    caplog: pytest.LogCaptureFixture,
) -> None:
    from squadron.codehost.github_cli import MAX_DISCUSSION_PAGES

    threads: dict[str, object] = {
        "pageInfo": {"hasNextPage": True, "endCursor": "c"},
        "nodes": [],
    }
    page: dict[str, object] = {"data": {"repository": {"pullRequest": {"reviewThreads": threads}}}}
    set_result(finding("x", "src/a.py:1"))
    pages = [(["gh", "api", "graphql"], ok(json.dumps(page))) for _ in range(MAX_DISCUSSION_PAGES)]
    arm(patched_host, *read_script()[:3], *pages, *write_script())  # type: ignore[arg-type]
    with caplog.at_level(logging.WARNING):
        result = cli_runner.invoke(app, INLINE_ARGS)
    assert result.exit_code == 1
    assert runner_of(patched_host).write_calls() == []
    assert any("pages of review threads" in r.getMessage() for r in caplog.records)
