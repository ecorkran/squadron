"""``sq review pr --post`` / ``--dry-run``: the D5 decision table (384).

Mirrors ``test_review_pr.py``'s ``patched_host`` seam. The zero-writes
assertion is the one 381 built ``FakeProcessRunner.write_calls()`` for: a
full invocation with no post flag must record no write at all, not merely no
comment write.
"""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import patch

import pytest
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.review.pr_comment import NOT_AN_APPROVAL
from tests.cli.pr_inline_support import threads_page
from tests.cli.pr_post_support import (
    HEAD_SHA,
)
from tests.cli.pr_post_support import (
    MARKER as _MARKER,
)
from tests.cli.pr_post_support import (
    PARITY_BASE as _PARITY_BASE,
)
from tests.cli.pr_post_support import (
    arm as _arm,
)
from tests.cli.pr_post_support import (
    comment as _comment,
)
from tests.cli.pr_post_support import (
    comment_from_deleted_account as _comment_from_deleted_account,
)
from tests.cli.pr_post_support import (
    comments_page as _comments_page,
)
from tests.cli.pr_post_support import (
    fail as _fail,
)
from tests.cli.pr_post_support import (
    fixture as _fixture,
)
from tests.cli.pr_post_support import (
    ok as _ok,
)
from tests.cli.pr_post_support import (
    post_result as _post_result,
)
from tests.cli.pr_post_support import (
    pr_resolve_payload as _pr_resolve_payload,
)
from tests.cli.pr_post_support import (
    runner_of as _runner_of,
)


@pytest.fixture(autouse=True)
def _hermetic_pr_repo(pr_review_repo: Path) -> None:
    """Every test here runs `sq review pr`, whose range resolution is real git.

    Without this the tests read whatever refs the surrounding checkout happens
    to carry, so they pass on a developer machine that has run a live review and
    fail in a clean clone.
    """


# ---------------------------------------------------------------------------
# Task 4.3 — the default and the --dry-run guard
# ---------------------------------------------------------------------------


def test_default_run_records_zero_write_calls(
    cli_runner: CliRunner, patched_host: dict[str, object], fake_result: object
) -> None:
    """No --post: FakeProcessRunner.write_calls() is empty across the whole invocation."""
    _arm(patched_host)
    result = cli_runner.invoke(app, _PARITY_BASE)

    assert result.exit_code == 0, result.output
    runner = _runner_of(patched_host)
    assert runner.write_calls() == []


def test_dry_run_without_post_exits_one_with_zero_calls(
    cli_runner: CliRunner, patched_host: dict[str, object], fake_result: object
) -> None:
    holder = patched_host["script_holder"]
    holder["script"] = []  # type: ignore[index]
    result = cli_runner.invoke(app, [*_PARITY_BASE, "--dry-run"])

    assert result.exit_code == 1
    assert "--dry-run requires --post" in result.output


# ---------------------------------------------------------------------------
# Task 5.5 — the D5 decision table, row by row
# ---------------------------------------------------------------------------


def test_no_marked_comments_posts(
    cli_runner: CliRunner, patched_host: dict[str, object], fake_result: object
) -> None:
    _arm(
        patched_host,
        (["gh", "api", "graphql", "-f"], _ok(_fixture("viewer.json"))),
        (["gh", "api", "--paginate"], _ok(_comments_page())),
        (["gh", "api", "graphql"], _ok(_pr_resolve_payload())),
        (
            ["gh", "api", "-X", "POST"],
            _ok(_post_result({"id": 1, "html_url": "https://example/1", "body": "x"})),
        ),
    )
    result = cli_runner.invoke(app, [*_PARITY_BASE, "--post"])

    assert result.exit_code == 0, result.output
    runner = _runner_of(patched_host)
    argvs = [call.argv for call in runner.write_calls()]
    assert any("POST" in argv for argv in argvs)
    assert not any("PATCH" in argv for argv in argvs)


@pytest.mark.parametrize(
    ("author", "own"), [("ecorkran", True), ("mikemikimike", False), (None, False)]
)
@pytest.mark.parametrize("inline", [[], ["--inline"]], ids=["plain", "inline"])
def test_only_the_operators_own_pull_request_is_posted_without_the_no_approval_line(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    fake_result: object,
    author: str | None,
    own: bool,
    inline: list[str],
) -> None:
    _arm(
        patched_host,
        (["gh", "api", "graphql", "-f"], _ok(_fixture("viewer.json"))),
        (["gh", "api", "--paginate"], _ok(_comments_page())),
        (["gh", "api", "graphql"], _ok(_pr_resolve_payload(author=author))),
        *([(["gh", "api", "graphql"], _ok(threads_page()))] if inline else []),
    )
    result = cli_runner.invoke(app, [*_PARITY_BASE, "--post", "--dry-run", *inline])

    assert result.exit_code == 0, result.output
    assert (NOT_AN_APPROVAL in result.stdout) is not own


def test_two_consecutive_posts_by_the_same_login_update(
    cli_runner: CliRunner, patched_host: dict[str, object], fake_result: object
) -> None:
    """First run posts; second finds its own comment and updates it."""
    _arm(
        patched_host,
        (["gh", "api", "graphql", "-f"], _ok(_fixture("viewer.json"))),
        (
            ["gh", "api", "--paginate"],
            _ok(_comments_page(_comment(7, "ecorkran", f"prior {_MARKER}", "2026-01-01T00:00:00Z"))),
        ),
        (["gh", "api", "graphql"], _ok(_pr_resolve_payload())),
        (
            ["gh", "api", "-X", "PATCH"],
            _ok(_post_result({"id": 7, "html_url": "https://example/7", "body": "x"})),
        ),
    )
    result = cli_runner.invoke(app, [*_PARITY_BASE, "--post"])

    assert result.exit_code == 0, result.output
    runner = _runner_of(patched_host)
    argvs = [call.argv for call in runner.write_calls()]
    assert any("PATCH" in argv and "issues/comments/7" in " ".join(argv) for argv in argvs)


def test_another_logins_marked_comment_is_not_updated(
    cli_runner: CliRunner, patched_host: dict[str, object], fake_result: object
) -> None:
    """A marked comment by another login: post_comment runs, no PATCH to its id."""
    _arm(
        patched_host,
        (["gh", "api", "graphql", "-f"], _ok(_fixture("viewer.json"))),
        (
            ["gh", "api", "--paginate"],
            _ok(
                _comments_page(
                    _comment(9, "someone-else", f"quoting {_MARKER}", "2026-01-01T00:00:00Z")
                )
            ),
        ),
        (["gh", "api", "graphql"], _ok(_pr_resolve_payload())),
        (
            ["gh", "api", "-X", "POST"],
            _ok(_post_result({"id": 10, "html_url": "https://example/10", "body": "x"})),
        ),
    )
    result = cli_runner.invoke(app, [*_PARITY_BASE, "--post"])

    assert result.exit_code == 0, result.output
    assert "someone-else" in result.output
    runner = _runner_of(patched_host)
    argvs = [call.argv for call in runner.write_calls()]
    assert any("POST" in argv for argv in argvs)
    assert not any("issues/comments/9" in " ".join(argv) for argv in argvs)


def test_a_deleted_accounts_marked_comment_is_reported_without_a_blank_author(
    cli_runner: CliRunner, patched_host: dict[str, object], fake_result: object
) -> None:
    """A comment with no user object at all is still reported legibly, not as a blank name."""
    _arm(
        patched_host,
        (["gh", "api", "graphql", "-f"], _ok(_fixture("viewer.json"))),
        (
            ["gh", "api", "--paginate"],
            _ok(
                _comments_page(
                    _comment_from_deleted_account(11, f"quoting {_MARKER}", "2026-01-01T00:00:00Z")
                )
            ),
        ),
        (["gh", "api", "graphql"], _ok(_pr_resolve_payload())),
        (
            ["gh", "api", "-X", "POST"],
            _ok(_post_result({"id": 12, "html_url": "https://example/12", "body": "x"})),
        ),
    )
    result = cli_runner.invoke(app, [*_PARITY_BASE, "--post"])

    assert result.exit_code == 0, result.output
    assert "Marked comment by , " not in result.output
    assert "an unknown author" in result.output


def test_several_of_my_own_updates_earliest_and_reports_rest(
    cli_runner: CliRunner, patched_host: dict[str, object], fake_result: object
) -> None:
    """Supplied out of chronological order: update the earliest, report the rest."""
    _arm(
        patched_host,
        (["gh", "api", "graphql", "-f"], _ok(_fixture("viewer.json"))),
        (
            ["gh", "api", "--paginate"],
            _ok(
                _comments_page(
                    _comment(2, "ecorkran", f"later {_MARKER}", "2026-03-01T00:00:00Z"),
                    _comment(1, "ecorkran", f"earlier {_MARKER}", "2026-01-01T00:00:00Z"),
                )
            ),
        ),
        (["gh", "api", "graphql"], _ok(_pr_resolve_payload())),
        (
            ["gh", "api", "-X", "PATCH"],
            _ok(_post_result({"id": 1, "html_url": "https://example/1", "body": "x"})),
        ),
    )
    result = cli_runner.invoke(app, [*_PARITY_BASE, "--post"])

    assert result.exit_code == 0, result.output
    assert "https://example/2" in result.output
    runner = _runner_of(patched_host)
    argvs = [call.argv for call in runner.write_calls()]
    assert any("issues/comments/1" in " ".join(argv) for argv in argvs)
    assert not any("issues/comments/2" in " ".join(argv) for argv in argvs)


def test_identity_refusal_exits_one_with_no_calls_after_identity(
    cli_runner: CliRunner, patched_host: dict[str, object], fake_result: object
) -> None:
    _arm(
        patched_host,
        (["gh", "api", "graphql", "-f"], _ok(json.dumps({"data": {"viewer": {"login": ""}}}))),
    )
    result = cli_runner.invoke(app, [*_PARITY_BASE, "--post"])

    assert result.exit_code == 1
    runner = _runner_of(patched_host)
    calls = runner.calls
    identity_index = next(
        i for i, call in enumerate(calls) if call.argv[:4] == ("gh", "api", "graphql", "-f")
    )
    assert calls[identity_index + 1 :] == []


def test_save_failed_post_succeeded_exits_one_for_save(
    cli_runner: CliRunner, patched_host: dict[str, object], fake_result: object
) -> None:
    """D6: the post is not gated on the save outcome."""
    _arm(
        patched_host,
        (["gh", "api", "graphql", "-f"], _ok(_fixture("viewer.json"))),
        (["gh", "api", "--paginate"], _ok(_comments_page())),
        (["gh", "api", "graphql"], _ok(_pr_resolve_payload())),
        (
            ["gh", "api", "-X", "POST"],
            _ok(_post_result({"id": 1, "html_url": "https://example/1", "body": "x"})),
        ),
    )
    with patch(
        "squadron.cli.commands.review_pr.save_review_result",
        side_effect=OSError("read-only filesystem"),
    ):
        result = cli_runner.invoke(app, ["review", "pr", "83", "--no-tools", "--post"])

    assert result.exit_code == 1, result.output
    runner = _runner_of(patched_host)
    argvs = [call.argv for call in runner.write_calls()]
    assert any("POST" in argv for argv in argvs)


# ---------------------------------------------------------------------------
# Task 5.6 — dry-run/real equality
# ---------------------------------------------------------------------------


def test_dry_run_stdout_equals_the_real_posts_body(
    cli_runner: CliRunner, patched_host: dict[str, object], fake_result: object
) -> None:
    _arm(
        patched_host,
        (["gh", "api", "graphql", "-f"], _ok(_fixture("viewer.json"))),
        (["gh", "api", "--paginate"], _ok(_comments_page())),
        (["gh", "api", "graphql"], _ok(_pr_resolve_payload())),
    )
    dry_result = cli_runner.invoke(app, [*_PARITY_BASE, "--post", "--dry-run"])
    assert dry_result.exit_code == 0, dry_result.output
    dry_body = dry_result.stdout

    _arm(
        patched_host,
        (["gh", "api", "graphql", "-f"], _ok(_fixture("viewer.json"))),
        (["gh", "api", "--paginate"], _ok(_comments_page())),
        (["gh", "api", "graphql"], _ok(_pr_resolve_payload())),
        (
            ["gh", "api", "-X", "POST"],
            _ok(_post_result({"id": 1, "html_url": "https://example/1", "body": "x"})),
        ),
    )
    real_result = cli_runner.invoke(app, [*_PARITY_BASE, "--post"])
    assert real_result.exit_code == 0, real_result.output

    runner = _runner_of(patched_host)
    post_calls = [c for c in runner.calls if "-X" in c.argv and "POST" in c.argv]
    assert post_calls, "no POST call recorded"
    posted_body = json.loads(post_calls[0].stdin or "{}")["body"]

    assert dry_body.strip() == posted_body.strip()


# ---------------------------------------------------------------------------
# Task 6.3 — the staleness statement, both branches, and the head-read refusal
# ---------------------------------------------------------------------------

_MOVED_HEAD = "cccccccccccccccccccccccccccccccccccccccc"


def test_moved_head_includes_the_staleness_line(
    cli_runner: CliRunner, patched_host: dict[str, object], fake_result: object
) -> None:
    """The live head differs from what was reviewed: the comment says so."""
    _arm(
        patched_host,
        (["gh", "api", "graphql", "-f"], _ok(_fixture("viewer.json"))),
        (["gh", "api", "--paginate"], _ok(_comments_page())),
        (["gh", "api", "graphql"], _ok(_pr_resolve_payload(head_sha=_MOVED_HEAD))),
        (
            ["gh", "api", "-X", "POST"],
            _ok(_post_result({"id": 1, "html_url": "https://example/1", "body": "x"})),
        ),
    )
    result = cli_runner.invoke(app, [*_PARITY_BASE, "--post", "--dry-run"])

    assert result.exit_code == 0, result.output
    assert "**Stale:**" in result.stdout
    assert HEAD_SHA[:7] in result.stdout
    assert _MOVED_HEAD[:7] in result.stdout


def test_unmoved_head_has_no_staleness_line(
    cli_runner: CliRunner, patched_host: dict[str, object], fake_result: object
) -> None:
    """The live head still matches what was reviewed: no staleness line anywhere."""
    _arm(
        patched_host,
        (["gh", "api", "graphql", "-f"], _ok(_fixture("viewer.json"))),
        (["gh", "api", "--paginate"], _ok(_comments_page())),
        (["gh", "api", "graphql"], _ok(_pr_resolve_payload(head_sha=HEAD_SHA))),
    )
    result = cli_runner.invoke(app, [*_PARITY_BASE, "--post", "--dry-run"])

    assert result.exit_code == 0, result.output
    assert "Stale" not in result.stdout


def test_head_read_failure_refuses_the_post_with_no_write(
    cli_runner: CliRunner, patched_host: dict[str, object], fake_result: object
) -> None:
    """The one site whose failure could plausibly be papered over (D7, D8).

    A transport failure at the post-time head re-read must exit 1 with zero
    writes and no comment posted — never a comment whose staleness statement
    could not be computed.
    """
    _arm(
        patched_host,
        (["gh", "api", "graphql", "-f"], _ok(_fixture("viewer.json"))),
        (["gh", "api", "--paginate"], _ok(_comments_page())),
        (["gh", "api", "graphql"], _fail(1, stdout='{"status":"500","message":"boom"}')),
    )
    result = cli_runner.invoke(app, [*_PARITY_BASE, "--post"])

    assert result.exit_code == 1, result.output
    runner = _runner_of(patched_host)
    assert runner.write_calls() == []
