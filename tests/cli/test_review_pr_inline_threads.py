"""``sq review pr --post --inline``: the review post and the already-posted rule (387 D1, D6, D7, D11).

The scripted repository's diff adds ``src/a.py:1`` and nothing else.
"""

from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import pytest
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.cli.commands.review_pr_post import post_review
from squadron.codehost.github_cli import GitHubCli
from squadron.codehost.models import FetchedRange
from squadron.review.postable_review import PostableReview
from squadron.review.pr_markers import finding_id, parse_reviewed_marker, parse_thread_marker
from squadron.review.rounds.changed_lines import ChangedLines
from tests.cli.conftest import SetResult
from tests.cli.pr_inline_support import (
    OPERATOR,
    SUMMARY_COMMENT_URL,
    existing_summary,
    finding,
    marked_body,
    posted_summary,
    read_script,
    review_calls,
    review_payload_of,
    review_write,
    summary_calls,
    summary_update,
    summary_write,
    thread_node,
    threads_page,
)
from tests.cli.pr_post_support import (
    BASE_SHA,
    GITHUB,
    HEAD_SHA,
    MARKER,
    MERGE_BASE,
    PARITY_BASE,
    RECORD,
    arm,
    comment,
    comments_page,
    fail,
    fixture,
    ok,
    runner_of,
    stub_review_result,
)
from tests.codehost.fake_runner import FakeProcessRunner

INLINE_ARGS = [*PARITY_BASE, "--post", "--inline"]
OTHER_SHA = "c" * 40
CHANGED_LINES = "squadron.cli.commands.review_pr_inline.compute_changed_lines"


@pytest.fixture(autouse=True)
def _hermetic_pr_repo(pr_review_repo: Path) -> None:
    """Range resolution is real git; never read the surrounding checkout's refs."""


def run_inline(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    *,
    threads: str | None = None,
    summaries: str | None = None,
    live_head: str = HEAD_SHA,
    review: bool = True,
    update: bool = False,
    args: list[str] | None = None,
):  # type: ignore[no-untyped-def]
    """Arm the reads and the writes the run is expected to make, then invoke.

    A run that posts threads updates the summary again afterwards, to add the reviewed marker.
    """
    writes = [
        *(
            [(["gh", "api", "-X", "PATCH"], ok(json.dumps({"id": 7, "html_url": "https://e/7"})))]
            if update
            else summary_write()
        ),
        *([*review_write(), *summary_update()] if review else []),
    ]
    arm(
        patched_host,
        *read_script(threads=threads, live_head=live_head, summaries=summaries),
        *writes,
    )
    return cli_runner.invoke(app, args or INLINE_ARGS)


def test_a_concern_on_an_added_line_posts_one_review_with_one_thread(
    cli_runner: CliRunner, patched_host: dict[str, object], set_result: SetResult
) -> None:
    set_result(finding("missing guard", "src/a.py:1"))
    result = run_inline(cli_runner, patched_host)

    assert result.exit_code == 0, result.output
    payload = review_payload_of(patched_host)
    assert payload["commit_id"] == HEAD_SHA
    assert payload["event"] == "COMMENT"
    assert SUMMARY_COMMENT_URL in payload["body"]
    (thread,) = payload["comments"]
    assert (thread["path"], thread["line"], thread["side"]) == ("src/a.py", 1, "RIGHT")
    marker = parse_thread_marker(thread["body"])
    assert marker is not None
    assert (marker.pr_key, marker.sha) == (RECORD.key, HEAD_SHA)
    assert marker.finding_id == finding_id("src/a.py", "missing guard")
    assert "Threads: 1 posted, 0 already on the pull request, 0 in the summary only" in result.output
    review_url = json.loads(fixture("review-post.json"))["html_url"]
    assert review_url in result.output


def test_a_run_by_the_pull_request_author_still_uses_the_fetched_head(
    cli_runner: CliRunner, patched_host: dict[str, object], set_result: SetResult
) -> None:
    set_result(finding("missing guard", "src/a.py:1"))
    arm(patched_host, *read_script(), *summary_write(), *review_write(), *summary_update())
    script = patched_host["script_holder"]["script"]  # type: ignore[index]
    resolve = fixture("pr83-resolve.json")
    own_pr = resolve.replace('"author":{"login":"mikemikimike"}', f'"author":{{"login":"{OPERATOR}"}}')
    assert own_pr != resolve
    index = next(i for i, (argv, _) in enumerate(script) if argv == ["gh", "api", "graphql"])
    script[index] = (script[index][0], ok(own_pr))

    result = cli_runner.invoke(app, INLINE_ARGS)
    assert result.exit_code == 0, result.output
    assert review_payload_of(patched_host)["commit_id"] == HEAD_SHA


def test_a_moved_head_adds_the_staleness_line_and_keeps_the_fetched_head_as_commit_id(
    cli_runner: CliRunner, patched_host: dict[str, object], set_result: SetResult
) -> None:
    set_result(finding("missing guard", "src/a.py:1"))
    result = run_inline(cli_runner, patched_host, live_head=OTHER_SHA)

    assert result.exit_code == 0, result.output
    assert f"the pull request is now at `{OTHER_SHA[:7]}`" in posted_summary(patched_host)
    assert review_payload_of(patched_host)["commit_id"] == HEAD_SHA


def test_commit_id_is_the_fetched_head_even_when_the_record_names_another() -> None:
    """D7: the lines were placed against the fetched range, so the review anchors to it."""
    record = replace(RECORD, head_sha=OTHER_SHA)
    fetched = FetchedRange(
        base_ref="main",
        head_ref="feature",
        base_sha=BASE_SHA,
        head_sha=HEAD_SHA,
        merge_base=MERGE_BASE,
        diff_range=f"{MERGE_BASE}...{HEAD_SHA}",
        changed_paths=("src/a.py",),
    )
    runner = FakeProcessRunner(
        [
            *read_script(live_head=OTHER_SHA),
            *summary_write(),
            *review_write(),
            *summary_update(),
        ]
    )
    host = GitHubCli(runner, frozenset({GITHUB}))
    result = stub_review_result(findings=[finding("missing guard", "src/a.py:1")])
    added = ChangedLines(paths=frozenset({"src/a.py"}), ranges={"src/a.py": [(1, 1)]})
    with patch(CHANGED_LINES, return_value=added):
        post_review(
            host,
            record,
            PostableReview.from_result(result, HEAD_SHA),
            dry_run=False,
            cwd=".",
            inline=True,
            fetched=fetched,
        )
    review = [c for c in runner.write_calls() if "pulls/83/reviews" in " ".join(c.argv)]
    assert json.loads(review[0].stdin or "{}")["commit_id"] == HEAD_SHA


def test_the_summary_ends_with_the_reviewed_marker_and_a_second_run_updates_it(
    cli_runner: CliRunner, patched_host: dict[str, object], set_result: SetResult
) -> None:
    set_result(finding("missing guard", "src/a.py:1"))
    result = run_inline(cli_runner, patched_host, summaries=existing_summary(), update=True)

    assert result.exit_code == 0, result.output
    calls = summary_calls(patched_host)
    assert len(calls) == 2
    assert all("PATCH" in c.argv and "issues/comments/7" in " ".join(c.argv) for c in calls)
    marker = parse_reviewed_marker(posted_summary(patched_host).split("\n")[-1])
    assert marker is not None and (marker.pr_key, marker.sha) == (RECORD.key, HEAD_SHA)


def _bodies(patched_host: dict[str, object]) -> list[str]:
    return [json.loads(c.stdin or "{}")["body"] for c in summary_calls(patched_host)]


def test_the_reviewed_marker_is_written_only_after_the_threads(
    cli_runner: CliRunner, patched_host: dict[str, object], set_result: SetResult
) -> None:
    set_result(finding("missing guard", "src/a.py:1"))
    result = run_inline(cli_runner, patched_host)

    assert result.exit_code == 0, result.output
    writes = runner_of(patched_host).write_calls()
    assert ["pulls/83/reviews" in " ".join(c.argv) for c in writes] == [False, True, False]
    first, last = _bodies(patched_host)
    assert "squadron-reviewed" not in first
    marker = parse_reviewed_marker(last.split("\n")[-1])
    assert marker is not None and marker.verdict == "CONCERNS"
    assert last.startswith(first)


def test_a_failed_thread_post_leaves_no_reviewed_marker(
    cli_runner: CliRunner, patched_host: dict[str, object], set_result: SetResult
) -> None:
    set_result(finding("missing guard", "src/a.py:1"))
    arm(
        patched_host,
        *read_script(),
        *summary_write(),
        (["gh", "api", "-X", "POST"], fail(1, stderr="host unreachable")),
    )
    result = cli_runner.invoke(app, INLINE_ARGS)

    assert result.exit_code == 1
    (body,) = _bodies(patched_host)
    assert "squadron-reviewed" not in body


def test_a_thread_the_operator_already_has_for_the_finding_is_not_posted_again(
    cli_runner: CliRunner, patched_host: dict[str, object], set_result: SetResult
) -> None:
    set_result(finding("missing guard", "src/a.py:1"))
    existing = thread_node(marked_body("missing guard"))
    result = run_inline(cli_runner, patched_host, threads=threads_page(existing), review=False)

    assert result.exit_code == 0, result.output
    assert len(runner_of(patched_host).write_calls()) == 1
    assert review_calls(patched_host) == []
    assert "Threads: 0 posted, 1 already on the pull request, 0 in the summary only" in result.output


def test_a_second_run_as_an_app_updates_its_summary_and_repeats_no_thread(
    cli_runner: CliRunner, patched_host: dict[str, object], set_result: SetResult
) -> None:
    """GraphQL names an app's thread author without the ``[bot]`` REST and viewer give (#459)."""
    set_result(finding("missing guard", "src/a.py:1"))
    app_login = "acme-reviews[bot]"
    thread = thread_node(marked_body("missing guard"))
    thread["comments"]["nodes"][0]["author"] = {"__typename": "Bot", "login": "acme-reviews"}
    summary = comment(7, app_login, MARKER, "2026-12-01T00:00:00Z")
    _identity, *reads = read_script(threads=threads_page(thread), summaries=comments_page(summary))
    viewer = ok(json.dumps({"data": {"viewer": {"login": app_login}}}))
    arm(
        patched_host,
        (["gh", "api", "graphql", "-f"], viewer),
        *reads,
        (["gh", "api", "-X", "PATCH"], ok(json.dumps({"id": 7, "html_url": "https://e/7"}))),
    )

    result = cli_runner.invoke(app, INLINE_ARGS)

    assert result.exit_code == 0, result.output
    (write,) = runner_of(patched_host).write_calls()
    assert "PATCH" in write.argv
    assert "Threads: 0 posted, 1 already on the pull request" in result.output
    assert "left untouched" not in result.output


def test_a_resolved_thread_still_counts_and_nothing_edits_a_thread(
    cli_runner: CliRunner, patched_host: dict[str, object], set_result: SetResult
) -> None:
    set_result(finding("missing guard", "src/a.py:1"))
    existing = thread_node(marked_body("missing guard"), resolved=True)
    result = run_inline(cli_runner, patched_host, threads=threads_page(existing), review=False)

    assert result.exit_code == 0, result.output
    assert len(runner_of(patched_host).write_calls()) == 1
    assert review_calls(patched_host) == []
    joined = [" ".join(c.argv) for c in runner_of(patched_host).calls]
    assert not any("resolveReviewThread" in c or "unresolve" in c for c in joined)


def test_a_persons_unmarked_thread_on_the_line_does_not_stop_a_new_thread(
    cli_runner: CliRunner, patched_host: dict[str, object], set_result: SetResult
) -> None:
    set_result(finding("missing guard", "src/a.py:1"))
    person = thread_node("please look at this line", author="mikemikimike")
    result = run_inline(cli_runner, patched_host, threads=threads_page(person))

    assert result.exit_code == 0, result.output
    assert len(review_payload_of(patched_host)["comments"]) == 1
    assert "ignored" not in result.output


def test_a_marked_thread_by_another_login_is_ignored_and_counted(
    cli_runner: CliRunner, patched_host: dict[str, object], set_result: SetResult
) -> None:
    set_result(finding("missing guard", "src/a.py:1"))
    theirs = thread_node(marked_body("missing guard"), author="someone-else")
    result = run_inline(cli_runner, patched_host, threads=threads_page(theirs))

    assert result.exit_code == 0, result.output
    assert len(review_payload_of(patched_host)["comments"]) == 1
    assert "1 squadron thread(s) by other logins on this pull request, ignored" in result.output


def test_a_partly_matched_review_posts_only_the_finding_without_a_thread(
    cli_runner: CliRunner, patched_host: dict[str, object], set_result: SetResult
) -> None:
    """One finding matches an outdated thread by id (its line is null); the other is new."""
    set_result(finding("first", "src/a.py:1"), finding("second", "src/a.py:1"))
    outdated = thread_node(marked_body("first"), outdated=True, thread_id="PRRT_9")
    result = run_inline(cli_runner, patched_host, threads=threads_page(outdated))

    assert result.exit_code == 0, result.output
    (thread,) = review_payload_of(patched_host)["comments"]
    marker = parse_thread_marker(thread["body"])
    assert marker is not None and marker.finding_id == finding_id("src/a.py", "second")
    assert "Threads: 1 posted, 1 already on the pull request" in result.output


def test_after_a_push_an_open_thread_with_another_id_nearby_still_matches(
    cli_runner: CliRunner, patched_host: dict[str, object], set_result: SetResult
) -> None:
    """The finding's text changed and the line moved by one: the open thread covers it (D6)."""
    set_result(finding("reworded concern", "src/a.py:1"))
    moved = thread_node(marked_body("the original wording", sha=OTHER_SHA), line=2)
    result = run_inline(cli_runner, patched_host, threads=threads_page(moved), review=False)

    assert result.exit_code == 0, result.output
    assert review_calls(patched_host) == []
    assert "1 already on the pull request" in result.output


@pytest.mark.parametrize(
    "findings",
    [
        [("elsewhere", "src/other.py:5")],
        [("no place", None)],
        [],
    ],
    ids=["outside-diff", "no-location", "no-findings"],
)
def test_nothing_to_thread_writes_the_summary_only_and_no_review(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    set_result: SetResult,
    findings: list[tuple[str, str | None]],
) -> None:
    set_result(*(finding(title, location) for title, location in findings))
    result = run_inline(cli_runner, patched_host, review=False)

    assert result.exit_code == 0, result.output
    assert len(runner_of(patched_host).write_calls()) == 1
    assert review_calls(patched_host) == []
    last = posted_summary(patched_host).split("\n")[-1]
    assert parse_reviewed_marker(last) is not None


def test_the_dry_run_prints_what_the_real_run_writes(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    set_result: SetResult,
    pr_review_repo: Path,
) -> None:
    set_result(finding("missing guard", "src/a.py:1"))
    dry = run_inline(cli_runner, patched_host, args=[*INLINE_ARGS, "--dry-run"], review=False)
    assert dry.exit_code == 0, dry.output
    assert runner_of(patched_host).write_calls() == []

    patched_host["runner"] = None
    real = run_inline(cli_runner, patched_host)
    assert real.exit_code == 0, real.output
    thread_text = review_payload_of(patched_host)["comments"][0]["body"]
    expected = f"{posted_summary(patched_host)}\n--- thread: src/a.py:1 ---\n{thread_text}\n"
    assert dry.stdout == expected


def test_without_inline_no_reviewed_marker_and_no_thread_reads(
    cli_runner: CliRunner, patched_host: dict[str, object], set_result: SetResult
) -> None:
    set_result(finding("missing guard", "src/a.py:1"))
    arm(patched_host, *read_script()[:3], *summary_write())
    result = cli_runner.invoke(app, [*PARITY_BASE, "--post"])

    assert result.exit_code == 0, result.output
    assert "squadron-reviewed" not in posted_summary(patched_host)
    assert review_calls(patched_host) == []
