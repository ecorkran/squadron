"""``sq pr create`` pushes the head branch itself, and what it refuses to push.

The host is scripted through the fake runner, so the scripted ``git push``
never reaches a remote; ``git merge-base --is-ancestor`` is scripted too,
because the host-side commit exists only in the script.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from click.testing import Result
from typer.testing import CliRunner

from squadron.cli.app import app
from tests.cli.pr_create_support import (
    CREATE_CALL,
    CREATED_RESPONSE,
    HEAD_BRANCH,
    HostHarness,
    Script,
    fail,
    gh_fixture,
    git,
    local_head_sha,
    ok,
    script_through,
)

pytestmark = pytest.mark.usefixtures("isolated_cf", "fake_composer")

HOST_SHA = "b" * 40
PUSH = ["git", "push"]
DEFAULT_BRANCH_CALL = ["gh", "api", "repos/ecorkran/squadron"]


def _branch_call(branch: str) -> list[str]:
    return ["gh", "api", f"repos/ecorkran/squadron/branches/{branch}"]


def _missing_on_host(repo: Path, branch: str = HEAD_BRANCH) -> Script:
    """Every read of a run whose head branch the host has never seen."""
    return [
        (["git", "remote"], ok("origin\n")),
        (["git", "remote", "get-url"], ok("https://github.com/ecorkran/squadron.git\n")),
        (["git", "rev-parse", "--abbrev-ref", "HEAD"], ok(f"{branch}\n")),
        (["gh", "api", "user"], ok(gh_fixture("user.json"))),
        (["git", "rev-parse", "HEAD"], ok(f"{local_head_sha(repo)}\n")),
        (_branch_call(branch), fail(1, stdout=gh_fixture("branch-404.json"))),
        (DEFAULT_BRANCH_CALL, ok(gh_fixture("repo.json"))),
    ]


def _host_at(repo: Path, host_sha: str, *, is_ancestor: int) -> Script:
    """Every read of a run whose host copy of the head branch is at *host_sha*."""
    local_sha = local_head_sha(repo)
    reads = script_through("default_branch", local_sha=local_sha, skip=("ls_remote",))
    return [
        *reads,
        (["git", "ls-remote", "origin"], ok(f"{host_sha}\trefs/heads/{HEAD_BRANCH}\n")),
        (["git", "merge-base", "--is-ancestor", host_sha, local_sha], fail(is_ancestor)),
    ]


def _run(cli_runner: CliRunner, host: HostHarness, script: Script, repo: Path, *flags: str) -> Result:
    host.script = script
    return cli_runner.invoke(app, ["pr", "create", "--cwd", str(repo), *flags])


def _unwrapped(result: Result) -> str:
    """The output with the console's line wrapping undone."""
    return " ".join(result.output.split())


def _argvs(host: HostHarness, prefix: list[str]) -> list[tuple[str, ...]]:
    return [call.argv for call in host.runner.calls if list(call.argv[: len(prefix)]) == prefix]


def test_head_missing_from_the_host_is_pushed_then_the_pr_is_created(
    cli_runner: CliRunner, pr_create_host: HostHarness, pr_create_repo: Path
) -> None:
    script = [
        *_missing_on_host(pr_create_repo),
        (PUSH, ok()),
        (CREATE_CALL, ok(CREATED_RESPONSE)),
    ]

    result = _run(cli_runner, pr_create_host, script, pr_create_repo)

    assert result.exit_code == 0, result.output
    assert _argvs(pr_create_host, PUSH) == [("git", "push", "-u", "origin", HEAD_BRANCH)]
    assert f"pushed {HEAD_BRANCH} to origin (github.com/ecorkran/squadron)" in result.output
    assert "https://github.com/ecorkran/squadron/pull/99" in result.output
    argvs = [call.argv for call in pr_create_host.runner.calls]
    create_index = next(i for i, argv in enumerate(argvs) if argv[:4] == tuple(CREATE_CALL))
    assert argvs.index(("git", "push", "-u", "origin", HEAD_BRANCH)) < create_index


def test_host_behind_local_gets_a_plain_push_then_the_pr_is_created(
    cli_runner: CliRunner, pr_create_host: HostHarness, pr_create_repo: Path
) -> None:
    script = [
        *_host_at(pr_create_repo, HOST_SHA, is_ancestor=0),
        (PUSH, ok()),
        (CREATE_CALL, ok(CREATED_RESPONSE)),
    ]

    result = _run(cli_runner, pr_create_host, script, pr_create_repo)

    assert result.exit_code == 0, result.output
    assert _argvs(pr_create_host, PUSH) == [("git", "push", "origin", HEAD_BRANCH)]
    assert len(pr_create_host.runner.write_calls()) == 1


def test_host_branch_with_commits_local_lacks_is_refused_without_a_push(
    cli_runner: CliRunner, pr_create_host: HostHarness, pr_create_repo: Path
) -> None:
    result = _run(
        cli_runner, pr_create_host, _host_at(pr_create_repo, HOST_SHA, is_ancestor=1), pr_create_repo
    )

    assert result.exit_code == 1
    assert HOST_SHA in result.output
    assert _argvs(pr_create_host, PUSH) == []
    assert pr_create_host.runner.write_calls() == []


def test_main_as_head_is_refused_without_a_push(
    cli_runner: CliRunner, pr_create_host: HostHarness, pr_create_repo: Path
) -> None:
    """``--base`` names another branch, so only the default-branch rule protects ``main``."""
    git(pr_create_repo, "checkout", "main")
    script = _missing_on_host(pr_create_repo, "main")

    result = _run(cli_runner, pr_create_host, script, pr_create_repo, "--base", "release")

    assert result.exit_code == 1
    assert "never pushes 'main', the host's default branch" in _unwrapped(result)
    assert _argvs(pr_create_host, PUSH) == []
    assert pr_create_host.runner.write_calls() == []


def test_the_base_branch_as_head_is_refused_without_a_push(
    cli_runner: CliRunner, pr_create_host: HostHarness, pr_create_repo: Path
) -> None:
    script = _missing_on_host(pr_create_repo)

    result = _run(cli_runner, pr_create_host, script, pr_create_repo, "--base", HEAD_BRANCH)

    assert result.exit_code == 1
    assert f"never pushes '{HEAD_BRANCH}', the pull request's base" in _unwrapped(result)
    assert _argvs(pr_create_host, PUSH) == []
    assert pr_create_host.runner.write_calls() == []


def test_failed_push_exits_non_zero_with_gits_message_and_no_pr(
    cli_runner: CliRunner, pr_create_host: HostHarness, pr_create_repo: Path
) -> None:
    rejection = "remote: Permission to ecorkran/squadron.git denied"
    script = [*_missing_on_host(pr_create_repo), (PUSH, fail(128, stderr=rejection))]

    result = _run(cli_runner, pr_create_host, script, pr_create_repo)

    assert result.exit_code == 1
    assert rejection in result.output
    assert len(_argvs(pr_create_host, PUSH)) == 1, "a failed push is not retried"
    assert pr_create_host.runner.write_calls() == []


def test_dry_run_does_not_push_and_says_a_real_run_would(
    cli_runner: CliRunner, pr_create_host: HostHarness, pr_create_repo: Path
) -> None:
    result = _run(
        cli_runner, pr_create_host, _missing_on_host(pr_create_repo), pr_create_repo, "--dry-run"
    )

    assert result.exit_code == 0, result.output
    assert "## What changed" in result.stdout
    assert f"would push {HEAD_BRANCH} to origin" in result.stderr
    assert _argvs(pr_create_host, PUSH) == []
    assert pr_create_host.runner.write_calls() == []
