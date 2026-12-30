"""Review-thread reads and the review post over ``gh`` (387 D7, D9)."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

import pytest

from squadron.codehost.errors import (
    HostCommandTimeoutError,
    HostUnreachableError,
    ReviewPostRejectedError,
    ReviewThreadsTruncatedError,
)
from squadron.codehost.github_cli import MAX_DISCUSSION_PAGES, GitHubCli
from squadron.codehost.github_parse import error_entry_text
from squadron.codehost.models import PullRequestRecord, ThreadDraft
from squadron.core.process_runner import ProcessResult, ProcessTimedOutError
from tests.codehost.fake_runner import FakeProcessRunner

FIXTURES = Path(__file__).parent / "fixtures" / "gh"


def test_rejection_message_holds_the_host_message_and_every_entry() -> None:
    error = ReviewPostRejectedError("Validation Failed", ["one", "two"])
    assert "Validation Failed" in str(error)
    assert "one" in str(error) and "two" in str(error)
    assert error.errors == ("one", "two")


def test_entry_helper_over_the_captured_422_gives_sorted_json() -> None:
    payload = json.loads((FIXTURES / "rest-422.json").read_text())
    entries = [error_entry_text(entry) for entry in payload["errors"]]
    assert entries == ['{"code": "invalid", "field": "head", "resource": "PullRequest"}']


def test_entry_helper_for_a_string_and_an_object_with_a_message() -> None:
    assert error_entry_text("plain") == "plain"
    assert error_entry_text({"message": "Line must be part of the diff"}) == (
        "Line must be part of the diff"
    )


# --- list_marked_threads (Task 10) --------------------------------------------------


KEY_PREFIX = "<!-- squadron-finding: github.com/ecorkran/squadron#4 "


def _record(number: int = 4) -> PullRequestRecord:
    return PullRequestRecord(
        host="github.com",
        owner="ecorkran",
        repository="squadron",
        number=number,
        base_ref="main",
        head_ref="feat",
        head_sha="b" * 40,
        url=f"https://github.com/ecorkran/squadron/pull/{number}",
    )


def _ok(text: str) -> ProcessResult:
    return ProcessResult(argv=(), returncode=0, stdout=text, stderr="")


def _page(nodes: list[dict[str, Any]], *, has_next: bool = False) -> str:
    return json.dumps(
        {
            "data": {
                "repository": {
                    "pullRequest": {
                        "reviewThreads": {
                            "pageInfo": {"hasNextPage": has_next, "endCursor": "c"},
                            "nodes": nodes,
                        }
                    }
                }
            }
        }
    )


def _node(
    body: str, *, author: str = "me", resolved: bool = False, outdated: bool = False
) -> dict[str, Any]:
    return {
        "id": "PRRT_1",
        "isResolved": resolved,
        "isOutdated": outdated,
        "comments": {
            "nodes": [
                {
                    "path": "src/a.py",
                    "line": None if outdated else 3,
                    "author": {"login": author},
                    "body": body,
                    "url": "https://example/c1",
                }
            ]
        },
    }


def _cli(*pages: str) -> GitHubCli:
    runner = FakeProcessRunner([(["gh", "api", "graphql"], _ok(page)) for page in pages])
    return GitHubCli(runner, frozenset({"github.com"}))


def test_the_captured_fixture_parses_with_resolved_outdated_and_null_line() -> None:
    page = (FIXTURES / "reviewthreads-with-state.json").read_text(encoding="utf-8")
    cli = _cli(page)
    threads = cli.list_marked_threads(_record(), marker="")
    assert threads
    assert any(t.resolved for t in threads)
    outdated = [t for t in threads if t.outdated]
    assert outdated and all(t.line is None for t in outdated)
    first = threads[0]
    assert first.id and first.path and first.author_login and first.body and first.url


def test_only_a_marker_at_the_start_of_the_first_comment_counts() -> None:
    quoted = _node("reply\n" + KEY_PREFIX + "sha=x id=y -->")
    marked = _node(KEY_PREFIX + "sha=x id=y -->\ntext", author="someone-else")
    cli = _cli(_page([quoted, marked]))
    (found,) = cli.list_marked_threads(_record(), marker=KEY_PREFIX)
    assert found.author_login == "someone-else"


def test_a_marker_for_pr_42_is_not_returned_for_pr_4() -> None:
    other = _node("<!-- squadron-finding: github.com/ecorkran/squadron#42 sha=x id=y -->")
    cli = _cli(_page([other]))
    assert cli.list_marked_threads(_record(), marker=KEY_PREFIX) == []


def test_the_marker_match_ignores_letter_case() -> None:
    cli = _cli(_page([_node(KEY_PREFIX.upper() + "sha=x id=y -->")]))
    assert len(cli.list_marked_threads(_record(), marker=KEY_PREFIX)) == 1


def test_resolved_and_outdated_threads_are_returned() -> None:
    body = KEY_PREFIX + "sha=x id=y -->"
    cli = _cli(_page([_node(body, resolved=True), _node(body, outdated=True)]))
    threads = cli.list_marked_threads(_record(), marker=KEY_PREFIX)
    assert [(t.resolved, t.outdated, t.line) for t in threads] == [
        (True, False, 3),
        (False, True, None),
    ]


def test_a_full_last_page_raises_and_warns_once(caplog: pytest.LogCaptureFixture) -> None:
    cli = _cli(*[_page([], has_next=True) for _ in range(MAX_DISCUSSION_PAGES)])
    with caplog.at_level(logging.WARNING, logger="squadron.codehost.github_cli"):
        with pytest.raises(ReviewThreadsTruncatedError):
            cli.list_marked_threads(_record(), marker=KEY_PREFIX)
    assert len([r for r in caplog.records if r.levelno == logging.WARNING]) == 1


# --- post_review_threads, request side (Task 11) -------------------------------------

_SHA = "d" * 40
_DRAFTS = [ThreadDraft("src/a.py", 3, "body one\n```x```"), ThreadDraft("src/b.py", 9, "body two")]


def _post_cli(outcome: ProcessResult | Exception) -> tuple[GitHubCli, FakeProcessRunner]:
    runner = FakeProcessRunner([(["gh", "api", "-X", "POST"], outcome)])
    return GitHubCli(runner, frozenset({"github.com"})), runner


def test_the_stdin_payload_is_a_comment_review_on_the_given_commit() -> None:
    cli, runner = _post_cli(_ok(json.dumps({"id": 5, "html_url": "https://example/r5"})))
    posted = cli.post_review_threads(_record(), commit_sha=_SHA, body="one line", threads=_DRAFTS)
    payload = json.loads(runner.calls[0].stdin or "")
    assert payload["event"] == "COMMENT"
    assert payload["commit_id"] == _SHA
    assert payload["body"] == "one line"
    assert [(c["path"], c["line"], c["side"], c["body"]) for c in payload["comments"]] == [
        ("src/a.py", 3, "RIGHT", "body one\n```x```"),
        ("src/b.py", 9, "RIGHT", "body two"),
    ]
    assert (posted.id, posted.url) == (5, "https://example/r5")


def test_no_body_travels_in_argv() -> None:
    cli, runner = _post_cli(_ok(json.dumps({"id": 5, "html_url": "u"})))
    cli.post_review_threads(_record(), commit_sha=_SHA, body="SECRET-BODY", threads=_DRAFTS)
    argv = runner.calls[0].argv
    assert "--input" in argv and "-" in argv
    assert not any("SECRET-BODY" in a or "body one" in a for a in argv)
    assert "repos/ecorkran/squadron/pulls/4/reviews" in argv


def test_a_timeout_is_the_classified_timeout_error() -> None:
    cli, _ = _post_cli(ProcessTimedOutError(("gh", "api"), 30.0))
    with pytest.raises(HostCommandTimeoutError):
        cli.post_review_threads(_record(), commit_sha=_SHA, body="b", threads=_DRAFTS)


def test_a_non_422_failure_is_the_classified_error() -> None:
    failed = ProcessResult(argv=(), returncode=1, stdout="", stderr="no route")
    cli, _ = _post_cli(failed)
    with pytest.raises(HostUnreachableError):
        cli.post_review_threads(_record(), commit_sha=_SHA, body="b", threads=_DRAFTS)


# --- the captured review-post responses (Task 12) ------------------------------------


def _fixture(name: str) -> str:
    return (FIXTURES / name).read_text(encoding="utf-8")


def test_the_captured_success_parses_to_a_posted_review() -> None:
    cli, _ = _post_cli(_ok(_fixture("review-post.json")))
    posted = cli.post_review_threads(_record(), commit_sha=_SHA, body="b", threads=_DRAFTS)
    assert posted.id == json.loads(_fixture("review-post.json"))["id"]
    assert posted.url.startswith("https://github.com/") and "pullrequestreview" in posted.url


@pytest.mark.parametrize(
    ("name", "entry"),
    [
        ("review-post-422-pending.json", "User can only have one pending review per pull request"),
        ("review-post-422-line.json", "Line could not be resolved"),
    ],
)
def test_each_captured_422_is_a_rejection_with_its_entries_and_the_hint(
    name: str, entry: str, caplog: pytest.LogCaptureFixture
) -> None:
    failed = ProcessResult(argv=(), returncode=1, stdout=_fixture(name), stderr="")
    cli, _ = _post_cli(failed)
    with caplog.at_level(logging.WARNING, logger="squadron.codehost.github_cli"):
        with pytest.raises(ReviewPostRejectedError) as raised:
            cli.post_review_threads(_record(), commit_sha=_SHA, body="b", threads=_DRAFTS)
    error = raised.value
    assert "Unprocessable Entity" in str(error)
    assert entry in str(error) and error.errors == (entry,)
    assert error.fix_hint and "pending review" in error.fix_hint
    assert "without --inline" in error.fix_hint
    assert len([r for r in caplog.records if r.levelno >= logging.WARNING]) == 1
