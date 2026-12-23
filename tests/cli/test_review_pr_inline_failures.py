"""``sq review pr --post --inline``: D9's failure table, the write rows (387).

The reads' rows (1-2) are in ``test_review_pr_inline.py``. Here the summary write and the
review post fail in turn: the summary goes first, so a failed review post leaves the
summary on the pull request and exits 1, and a failed summary write leaves nothing and
never reaches the review post.
"""

from __future__ import annotations

import logging
from pathlib import Path

import pytest
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.codehost.github_cli import HOST_COMMAND_TIMEOUT_SECONDS
from squadron.codehost.github_reviews import REVIEW_REJECTED_HINT
from squadron.core.process_runner import ProcessResult, ProcessTimedOutError
from tests.cli.conftest import SetResult
from tests.cli.pr_inline_support import (
    finding,
    read_script,
    review_calls,
    summary_calls,
    summary_write,
)
from tests.cli.pr_post_support import PARITY_BASE, arm, fail, fixture

INLINE_ARGS = [*PARITY_BASE, "--post", "--inline"]
REVIEW_POST = ["gh", "api", "-X", "POST"]


@pytest.fixture(autouse=True)
def _hermetic_pr_repo(pr_review_repo: Path) -> None:
    """Range resolution is real git; never read the surrounding checkout's refs."""


def _assert_warned(caplog: pytest.LogCaptureFixture) -> None:
    assert any(r.levelno >= logging.WARNING for r in caplog.records)


def test_a_failed_summary_write_exits_one_and_never_posts_the_review(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    set_result: SetResult,
    caplog: pytest.LogCaptureFixture,
) -> None:
    set_result(finding("missing guard", "src/a.py:1"))
    arm(
        patched_host,
        *read_script(),
        (REVIEW_POST, fail(1, '{"status":"500","message":"boom"}')),
    )
    with caplog.at_level(logging.WARNING):
        result = cli_runner.invoke(app, INLINE_ARGS)

    assert result.exit_code == 1, result.output
    assert len(summary_calls(patched_host)) == 1, "one attempt, no retry"
    assert review_calls(patched_host) == []
    _assert_warned(caplog)


@pytest.mark.parametrize(
    ("capture", "cause"),
    [
        ("review-post-422-pending.json", "pending review"),
        ("review-post-422-line.json", "Line could not be resolved"),
    ],
    ids=["pending-review", "line-refused"],
)
def test_a_rejected_review_keeps_the_summary_and_reports_the_host_message_and_hint(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    set_result: SetResult,
    caplog: pytest.LogCaptureFixture,
    capture: str,
    cause: str,
) -> None:
    set_result(finding("missing guard", "src/a.py:1"))
    arm(
        patched_host,
        *read_script(),
        *summary_write(),
        (REVIEW_POST, fail(1, stdout=fixture(capture))),
    )
    with caplog.at_level(logging.WARNING):
        result = cli_runner.invoke(app, INLINE_ARGS)

    assert result.exit_code == 1, result.output
    assert len(summary_calls(patched_host)) == 1
    assert len(review_calls(patched_host)) == 1, "the review is posted once, never retried"
    flattened = " ".join(result.output.split())
    assert "Unprocessable Entity" in flattened
    assert cause in flattened
    assert " ".join(REVIEW_REJECTED_HINT.split()) in flattened
    _assert_warned(caplog)


_REVIEW_FAILURES: dict[str, ProcessResult | Exception] = {
    "timeout": ProcessTimedOutError(tuple(REVIEW_POST), float(HOST_COMMAND_TIMEOUT_SECONDS)),
    "unreachable": fail(1, stderr="dial tcp: no route to host"),
    "server-error": fail(1, '{"status":"502","message":"Bad Gateway"}'),
    "rate-limit": fail(1, '{"status":"429","message":"API rate limit exceeded"}'),
    "lost-auth": fail(4, stderr="authentication required"),
}


@pytest.mark.parametrize("failure", list(_REVIEW_FAILURES), ids=list(_REVIEW_FAILURES))
def test_a_failed_review_post_keeps_the_summary_and_exits_one(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    set_result: SetResult,
    caplog: pytest.LogCaptureFixture,
    failure: str,
) -> None:
    set_result(finding("missing guard", "src/a.py:1"))
    arm(
        patched_host,
        *read_script(),
        *summary_write(),
        (REVIEW_POST, _REVIEW_FAILURES[failure]),
    )
    with caplog.at_level(logging.WARNING):
        result = cli_runner.invoke(app, INLINE_ARGS)

    assert result.exit_code == 1, result.output
    assert len(summary_calls(patched_host)) == 1
    assert len(review_calls(patched_host)) == 1, "one attempt, no retry"
    assert "Threads:" not in result.output, "no counts for a post that did not finish"
    _assert_warned(caplog)
