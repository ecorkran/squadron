"""``sq review pr --background``: what follows the start (slice 484)."""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import pytest
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.cli.background import launcher
from squadron.pipeline.background_review import BackgroundReview, PostState
from tests.cli.background.code_host import NUMBER, Behavior, Call, CodeHost, SshMode
from tests.cli.background.review_project import (
    FAILING,
    SLICE_BRANCH,
    saved_reviews,
    start_review,
)
from tests.cli.background.support import ALIAS, OTHER_ALIAS, HttpError, Scratch
from tests.conftest import run_test_git
from tests.recipes.support import decisions_text

PR = str(NUMBER)
PR_REVIEW = f"pr-{PR}-review.code.md"


def _reviewed(scratch: Scratch, *arguments: str) -> BackgroundReview:
    """The record of a pull request review that started, once it has ended."""
    return scratch.wait_for_review(start_review(scratch, "pr", PR, *arguments))


def _failure(record: BackgroundReview) -> tuple[str | None, str]:
    assert record.status == "failed" and record.failure is not None
    return record.failure.kind, record.failure.message


def _saved(record: BackgroundReview) -> list[str]:
    return [Path(saved.path).name for saved in record.reviews]


def test_the_fetch_takes_longer_than_the_start_may(
    review_scratch: Scratch, code_host: CodeHost, monkeypatch: pytest.MonkeyPatch
) -> None:
    bound = 10.0  # a loaded machine still has to start Python in it
    monkeypatch.setattr(launcher, "READY_TIMEOUT_S", bound)
    code_host.set_ssh(SshMode.HOLD)
    arguments = ["review", "pr", PR, "--background", "--model", ALIAS]
    monkeypatch.setattr(sys, "argv", ["sq", *arguments])
    result = CliRunner().invoke(app, arguments)
    receipt = json.loads(result.stdout)
    assert receipt["started"] is True, receipt
    code_host.wait_for_fetch()
    time.sleep(bound)
    assert review_scratch.reviews.load(receipt["run_id"]).status == "running"
    code_host.set_ssh(SshMode.SERVE)
    assert review_scratch.wait_for_review(receipt).status == "completed"


def test_the_fetch_fails(review_scratch: Scratch, code_host: CodeHost) -> None:
    code_host.set_ssh(SshMode.FAIL)
    record = _reviewed(review_scratch, "--post")
    kind, message = _failure(record)
    assert kind == "git_failed"
    assert "refused" in message
    assert (record.reviews, record.post) == ([], PostState.NOT_POSTED)


@pytest.mark.usefixtures("code_host")
def test_there_is_no_worktree(review_scratch: Scratch) -> None:
    root = Path.home() / ".config" / "squadron" / "worktrees"
    root.parent.mkdir(parents=True, exist_ok=True)
    root.write_text("in the way")
    record = _reviewed(review_scratch)
    assert _failure(record)[0] == "git_failed"
    assert review_scratch.model.requests == 0


def test_the_range_is_empty(review_scratch: Scratch, code_host: CodeHost) -> None:
    base = run_test_git(review_scratch.project, "rev-parse", "main").strip()
    head_ref = f"+main:refs/pull/{PR}/head"
    run_test_git(review_scratch.project, "push", "-q", str(code_host.bare), head_ref)
    code_host.describe(base, base)
    assert _failure(_reviewed(review_scratch))[0] == "nothing_to_review"
    assert review_scratch.model.requests == 0


@pytest.mark.parametrize(
    ("behavior", "kind"),
    [(Behavior.UNAUTHENTICATED, "missing_credential"), (Behavior.UNREACHABLE, "host_failed")],
)
def test_the_host_does_not_give_the_discussions(
    review_scratch: Scratch, code_host: CodeHost, behavior: Behavior, kind: str
) -> None:
    code_host.set(Call.DISCUSSIONS, behavior)
    assert _failure(_reviewed(review_scratch))[0] == kind


def test_a_review_that_is_posted(review_scratch: Scratch, code_host: CodeHost) -> None:
    record = _reviewed(review_scratch, "--post")
    assert (record.status, record.post) == ("completed", PostState.POSTED)
    assert _saved(record) == [PR_REVIEW]
    assert [written.call for written in code_host.writes()] == [Call.POST]


def test_the_host_refuses_the_post(review_scratch: Scratch, code_host: CodeHost) -> None:
    code_host.set(Call.POST, Behavior.REFUSE)
    record = _reviewed(review_scratch, "--post")
    kind, message = _failure(record)
    assert kind == "post_failed"
    assert "Validation Failed" in message
    assert record.post is PostState.NOT_POSTED
    assert _saved(record) == saved_reviews(review_scratch.project) == [PR_REVIEW]


def test_the_provider_of_the_judge_fails(review_scratch: Scratch, code_host: CodeHost) -> None:
    review_scratch.model.reply = lambda asked: (
        HttpError(message="no judge today") if asked.model == "other-model" else FAILING
    )
    record = _reviewed(review_scratch, "--post", "--judge", "--judge-model", OTHER_ALIAS)
    kind, message = _failure(record)
    assert kind == "judge_failed"
    assert "no judge today" in message
    assert record.post is PostState.NOT_POSTED
    assert code_host.writes() == []
    assert [(Path(saved.path).name, saved.verdict) for saved in record.reviews] == [(PR_REVIEW, "FAIL")]


def test_a_sort_that_is_not_posted(review_scratch: Scratch, code_host: CodeHost) -> None:
    review_scratch.model.reply = lambda asked: (
        decisions_text(("F1", "FIX")) if asked.model == "other-model" else FAILING
    )
    record = _reviewed(review_scratch, "--judge", "--judge-model", OTHER_ALIAS)
    assert (record.status, record.post) == ("completed", None)
    assert f"Judge ({OTHER_ALIAS}): 1 sorted: 0 block, 1 fix" in Path(record.log_path).read_text()
    assert code_host.writes() == []


@pytest.mark.usefixtures("code_host")
@pytest.mark.parametrize("arguments", [["pr", PR], ["code", "--diff", "main"]], ids=["pr", "unnamed"])
def test_the_provider_fails(review_scratch: Scratch, arguments: list[str]) -> None:
    run_test_git(review_scratch.project, "checkout", "-q", SLICE_BRANCH)
    review_scratch.model.reply = lambda _: HttpError(message="no review today")
    record = review_scratch.wait_for_review(start_review(review_scratch, *arguments))
    kind, message = _failure(record)
    assert kind == "provider_error"
    assert "no review today" in message
    assert record.reviews == []
    assert saved_reviews(review_scratch.project) == []
