"""D8: transport failure and timeout at each of the four post-path host calls.

Kept separate from ``test_review_pr_post.py``'s decision table: this is one
assertion shape (exit 1, zero writes) applied across four call sites, and
mixing it into the semantic table would obscure both.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.codehost.github_cli import HOST_COMMAND_TIMEOUT_SECONDS
from squadron.core.process_runner import ProcessResult, ProcessTimedOutError
from tests.cli.pr_post_support import (
    PARITY_BASE as _PARITY_BASE,
)
from tests.cli.pr_post_support import (
    arm as _arm,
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
    pr_resolve_payload as _pr_resolve_payload,
)
from tests.cli.pr_post_support import (
    runner_of as _runner_of,
)
from tests.codehost.fake_runner import FakeProcessRunner


@pytest.fixture(autouse=True)
def _hermetic_pr_repo(pr_review_repo: Path) -> None:
    """Every test here runs `sq review pr`, whose range resolution is real git.

    Without this the tests read whatever refs the surrounding checkout happens
    to carry, so they pass on a developer machine that has run a live review and
    fail in a clean clone.
    """


#: (label, script tail up to and including the failing call). Each entry's
#: failing call is the last one in the tail; sites after it are never reached
#: on a real run, so nothing follows it in the script.
_SITE_SCRIPT_PREFIXES: dict[str, list[tuple[list[str], ProcessResult | Exception]]] = {
    "identity": [],
    "discovery": [(["gh", "api", "graphql", "-f"], _ok(_fixture("viewer.json")))],
    "head_read": [
        (["gh", "api", "graphql", "-f"], _ok(_fixture("viewer.json"))),
        (["gh", "api", "--paginate"], _ok(_comments_page())),
    ],
    "write": [
        (["gh", "api", "graphql", "-f"], _ok(_fixture("viewer.json"))),
        (["gh", "api", "--paginate"], _ok(_comments_page())),
        (["gh", "api", "graphql"], _ok(_pr_resolve_payload())),
    ],
}

_SITE_FAILING_CALL: dict[str, list[str]] = {
    "identity": ["gh", "api", "graphql", "-f"],
    "discovery": ["gh", "api", "--paginate"],
    "head_read": ["gh", "api", "graphql"],
    "write": ["gh", "api", "-X", "POST"],
}


def _assert_no_successful_write(runner: FakeProcessRunner, *, site: str) -> None:
    """No comment was ever actually written, at any of the four sites.

    At ``identity``, ``discovery``, and ``head_read`` the failure happens
    strictly before the write call is ever made, so ``write_calls()`` — which
    counts any recorded ``-X POST``/``-X PATCH`` argv, attempted or not — is
    empty outright. At ``write`` the failing call *is* the one write attempt:
    it is recorded (an accurate account of what was tried), but it never
    returned a comment, so there is exactly one attempt and never a second
    one racing in to duplicate it.
    """
    writes = runner.write_calls()
    if site == "write":
        assert len(writes) == 1, "expected exactly one write attempt, not a retry or a duplicate"
    else:
        assert writes == []


@pytest.mark.parametrize("site", ["identity", "discovery", "head_read", "write"])
def test_transport_failure_at_each_site_exits_one_with_zero_writes(
    cli_runner: CliRunner, patched_host: dict[str, object], fake_result: object, site: str
) -> None:
    failing_call = _SITE_FAILING_CALL[site]
    _arm(
        patched_host,
        *_SITE_SCRIPT_PREFIXES[site],
        (failing_call, _fail(1, '{"status":"500","message":"boom"}')),
    )
    result = cli_runner.invoke(app, [*_PARITY_BASE, "--post"])

    assert result.exit_code == 1, result.output
    runner = _runner_of(patched_host)
    _assert_no_successful_write(runner, site=site)
    if site == "head_read":
        # The one site whose failure could plausibly be papered over by
        # omitting the staleness line — assert no comment reached the host.
        assert not any("POST" in call.argv or "PATCH" in call.argv for call in runner.calls)


@pytest.mark.parametrize("site", ["identity", "discovery", "head_read", "write"])
def test_scripted_timeout_at_each_site_exits_one_with_zero_writes(
    cli_runner: CliRunner, patched_host: dict[str, object], fake_result: object, site: str
) -> None:
    failing_call = _SITE_FAILING_CALL[site]
    _arm(
        patched_host,
        *_SITE_SCRIPT_PREFIXES[site],
        (failing_call, ProcessTimedOutError(failing_call, float(HOST_COMMAND_TIMEOUT_SECONDS))),
    )
    result = cli_runner.invoke(app, [*_PARITY_BASE, "--post"])

    assert result.exit_code == 1, result.output
    runner = _runner_of(patched_host)
    _assert_no_successful_write(runner, site=site)


def test_every_post_path_call_carries_the_host_timeout(
    cli_runner: CliRunner, patched_host: dict[str, object], fake_result: object
) -> None:
    _arm(
        patched_host,
        (["gh", "api", "graphql", "-f"], _ok(_fixture("viewer.json"))),
        (["gh", "api", "--paginate"], _ok(_comments_page())),
        (["gh", "api", "graphql"], _ok(_pr_resolve_payload())),
        (
            ["gh", "api", "-X", "POST"],
            _ok(json.dumps({"id": 1, "html_url": "https://example/1", "body": "x"})),
        ),
    )
    result = cli_runner.invoke(app, [*_PARITY_BASE, "--post"])

    assert result.exit_code == 0, result.output
    runner = _runner_of(patched_host)
    # The last four recorded calls are exactly identity, discovery, the head
    # re-read, and the write — everything the resolve+fetch+discussion script
    # makes precedes them.
    post_path_calls = runner.calls[-4:]
    assert len(post_path_calls) == 4
    for call in post_path_calls:
        assert call.timeout == HOST_COMMAND_TIMEOUT_SECONDS


def test_save_succeeded_write_failed_leaves_the_artifact_in_place(
    cli_runner: CliRunner, patched_host: dict[str, object], fake_result: object, tmp_path: Path
) -> None:
    """A failed post must never touch what the save step already wrote."""
    _arm(
        patched_host,
        (["gh", "api", "graphql", "-f"], _ok(_fixture("viewer.json"))),
        (["gh", "api", "--paginate"], _ok(_comments_page())),
        (["gh", "api", "graphql"], _ok(_pr_resolve_payload())),
        (["gh", "api", "-X", "POST"], _fail(1, '{"status":"500","message":"boom"}')),
    )
    result = cli_runner.invoke(
        app, ["review", "pr", "83", "--no-tools", "--reviews-dir", str(tmp_path), "--post"]
    )

    assert result.exit_code == 1, result.output
    saved = list(tmp_path.glob("*review*"))
    assert saved, "expected the save step's artifact to remain on disk"
