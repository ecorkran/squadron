"""Tests for ``sq review pr``.

Resolution and fetch reuse ``sq pr show``'s exact sequence (``pr.py``'s
``resolve_and_fetch_pull_request``), so the seam patched here is the same one
``test_pr_show.py`` patches — do not invent a second one.
"""

from __future__ import annotations

import json
from collections.abc import Iterator
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.cli.commands.review_pr import assemble_pr_metadata
from squadron.cli.commands.review_recipe import CliPersist
from squadron.codehost.github_cli import GitHubCli
from squadron.codehost.models import (
    PullRequestRecord,
    PullRequestState,
    RefRole,
    ResolvedPullRequest,
    ReviewDiscussion,
)
from squadron.codehost.refs import local_ref
from squadron.codehost.worktree import ScratchWorktree, WorktreeCreationError
from squadron.config.manager import set_config
from squadron.core.process_runner import ProcessResult
from squadron.review.default_reviewer import CODE_REVIEW_MODEL, CODE_REVIEW_RECIPE
from squadron.review.git_utils import changed_paths
from squadron.review.persistence import REVIEWS_DIR
from squadron.review.reviews_dir import ReviewsDirRule
from squadron.review.templates import ReviewTemplate
from tests.codehost.fake_runner import FakeProcessRunner
from tests.conftest import run_test_git
from tests.providers.sdk.scripted_client import ScriptedClient
from tests.review.command_review.support import (
    RAN_LINE,
    RECIPE,
    answered,
    commit_files,
    write_python_rule,
)

GITHUB = "github.com"
_FIXTURES = Path(__file__).parent.parent / "codehost" / "fixtures" / "gh"

BASE_SHA = "4edf5f1709489da9494906b2178e27dea6a9ae10"
HEAD_SHA = "b67cf55495f01bc2da843d8f96c767a11770e330"
MERGE_BASE = "1111111111111111111111111111111111111111"


@pytest.fixture(autouse=True)
def _hermetic_pr_repo(pr_review_repo: Path) -> None:
    """Every test here runs `sq review pr`, whose range resolution is real git.

    Without this the tests read whatever refs the surrounding checkout happens
    to carry, so they pass on a developer machine that has run a live review and
    fail in a clean clone.
    """


def _fixture(name: str) -> str:
    return (_FIXTURES / name).read_text(encoding="utf-8")


def _ok(stdout: str = "") -> ProcessResult:
    return ProcessResult(argv=(), returncode=0, stdout=stdout, stderr="")


def _resolve_and_fetch_script() -> list[tuple[list[str], ProcessResult | Exception]]:
    """Every process call target resolution + fetch makes (mirrors test_pr_show.py)."""
    return [
        (["git", "remote"], _ok("origin\n")),
        (["git", "remote", "get-url"], _ok(f"https://{GITHUB}/ecorkran/squadron.git\n")),
        (["gh", "api", "graphql"], _ok(_fixture("pr83-resolve.json"))),
        (["git", "fetch"], _ok()),
        (["git", "rev-parse", "--verify"], _ok(BASE_SHA)),
        (["git", "rev-parse", "--verify"], _ok(HEAD_SHA)),
        (["git", "merge-base"], _ok(MERGE_BASE)),
        (["git", "diff", "--name-only"], _ok("src/a.py\nsrc/b.py\n")),
    ]


@pytest.fixture
def hosts_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    config_dir = tmp_path / "gh"
    config_dir.mkdir()
    (config_dir / "hosts.yml").write_text(f"{GITHUB}:\n  user: ecorkran\n")
    monkeypatch.setenv("GH_CONFIG_DIR", str(config_dir))
    return config_dir


@pytest.fixture
def patched_host(monkeypatch: pytest.MonkeyPatch, hosts_file: Path) -> Iterator[dict[str, object]]:
    """Patch the factory pr.py calls — the same seam test_pr_show.py patches.

    review_pr.py imports resolve_and_fetch_pull_request from pr.py, which is
    where build_github_host is actually called, so this is the same, single
    patch point for both commands.
    """
    captured: dict[str, object] = {"runner": None}
    script_holder: dict[str, list[tuple[list[str], ProcessResult | Exception]]] = {"script": []}

    def _build(_runner: object) -> GitHubCli:
        from squadron.codehost.github_config import read_gh_hosts

        fake = FakeProcessRunner(script_holder["script"])
        captured["runner"] = fake
        return GitHubCli(fake, frozenset({GITHUB, *read_gh_hosts()}))

    monkeypatch.setattr("squadron.cli.commands.pr.build_github_host", _build)
    captured["script_holder"] = script_holder  # type: ignore[assignment]
    yield captured


# ---------------------------------------------------------------------------
# assemble_pr_metadata — unit-level, no CLI invocation
# ---------------------------------------------------------------------------


class _FakeHost(GitHubCli):
    """A host with fixed discussions. Nothing is scripted, so a call that runs a command fails."""

    def __init__(self, discussions: list[ReviewDiscussion]) -> None:
        super().__init__(FakeProcessRunner([]), frozenset({GITHUB}))
        self._discussions = discussions

    def list_unresolved_discussions(self, record: PullRequestRecord) -> list[ReviewDiscussion]:
        return self._discussions


def _resolved(
    *, body: str = "PR body text", linked_issue_numbers: tuple[int, ...] = ()
) -> ResolvedPullRequest:
    record = PullRequestRecord(
        host=GITHUB,
        owner="ecorkran",
        repository="squadron",
        number=83,
        base_ref="main",
        head_ref="feature/x",
        head_sha=HEAD_SHA,
        url=f"https://{GITHUB}/ecorkran/squadron/pull/83",
    )
    return ResolvedPullRequest(
        record=record,
        title="Harden diff-only code review prompts",
        body=body,
        state=PullRequestState.OPEN,
        author_login="mikemikimike",
        base_sha=BASE_SHA,
        is_cross_repository=True,
        head_repository="mikemikimike/squadron",
        linked_issue_numbers=linked_issue_numbers,
    )


def test_assemble_pr_metadata_carries_title_and_body() -> None:
    resolved = _resolved(body="Fixes the thing.")
    metadata = assemble_pr_metadata(resolved, _FakeHost([]))

    assert "Harden diff-only code review prompts" in metadata
    assert "Fixes the thing." in metadata


def test_assemble_pr_metadata_carries_linked_issue_numbers() -> None:
    resolved = _resolved(linked_issue_numbers=(82, 91))
    metadata = assemble_pr_metadata(resolved, _FakeHost([]))

    assert "#82" in metadata
    assert "#91" in metadata


def test_assemble_pr_metadata_carries_unresolved_discussions() -> None:
    discussion = ReviewDiscussion(
        path="src/x.py",
        line=12,
        author_login="someone",
        body="please fix this",
        url="https://example/1",
    )
    resolved = _resolved()
    metadata = assemble_pr_metadata(resolved, _FakeHost([discussion]))

    assert "src/x.py:12" in metadata
    assert "someone" in metadata
    assert "please fix this" in metadata


def test_discussion_fetch_failure_renders_as_an_adapter_error_not_a_traceback(
    patched_host: dict[str, object], monkeypatch: pytest.MonkeyPatch
) -> None:
    """F002 of the 382 code review: ``assemble_pr_metadata`` reaches the network too.

    It fetches unresolved discussions over the adapter, so a transport/auth failure there
    is an adapter failure like any other and must take the same rendered exit-1 path as a
    failed resolve — not escape as an unhandled traceback.
    """
    from squadron.codehost.errors import HostResponseMalformedError

    _arm(patched_host)

    def _raise(_self: object, _record: object) -> list[object]:
        raise HostResponseMalformedError(("gh", "graphql"), "reviewThreads missing from response")

    monkeypatch.setattr(GitHubCli, "list_unresolved_discussions", _raise)

    result = CliRunner().invoke(app, ["review", "pr", "83"])

    assert result.exit_code == 1
    assert result.exception is None or isinstance(result.exception, SystemExit)


def test_worktree_creation_failure_renders_as_an_error_panel_not_a_traceback(
    patched_host: dict[str, object], monkeypatch: pytest.MonkeyPatch
) -> None:
    """929 D4: a WorktreeError from worktree setup (e.g. a metadata lock timeout) exits 1
    with an error panel, not an unhandled traceback."""
    _arm(patched_host)

    def _raise(_self: object) -> ScratchWorktree:
        raise WorktreeCreationError(Path("/tmp/fake"), "boom")

    monkeypatch.setattr(ScratchWorktree, "__enter__", _raise)

    result = CliRunner().invoke(app, ["review", "pr", "83"])

    assert result.exit_code == 1
    assert result.exception is None or isinstance(result.exception, SystemExit)
    assert "boom" in result.stderr


def _discussion(body: str, *, author: str = "someone") -> ReviewDiscussion:
    return ReviewDiscussion(
        path="src/x.py", line=12, author_login=author, body=body, url="https://example/1"
    )


def test_a_squadron_thread_is_left_out_and_a_persons_thread_on_the_line_stays() -> None:
    """387 D13: a marked thread is dropped whoever posted it; its neighbour is kept."""
    marked = "<!-- squadron-finding: github.com/ecorkran/squadron#83 sha=abc id=def -->\ntext"
    metadata = assemble_pr_metadata(
        _resolved(),
        _FakeHost([_discussion(marked, author="ecorkran"), _discussion("a human remark")]),
    )

    assert "a human remark" in metadata
    assert "squadron-finding" not in metadata


def test_only_squadron_threads_leave_no_discussions_heading() -> None:
    marked = "<!-- squadron-finding: github.com/ecorkran/squadron#83 sha=abc id=def -->\ntext"
    metadata = assemble_pr_metadata(_resolved(), _FakeHost([_discussion(marked)]))

    assert "Unresolved discussions" not in metadata


def test_assemble_pr_metadata_no_discussions_has_no_discussions_section() -> None:
    resolved = _resolved()
    metadata = assemble_pr_metadata(resolved, _FakeHost([]))

    assert "Unresolved discussions" not in metadata


# ---------------------------------------------------------------------------
# Shared resolution helper — same record/range sq pr show produces
# ---------------------------------------------------------------------------


@pytest.fixture
def captured_review(monkeypatch: pytest.MonkeyPatch) -> list[dict[str, object]]:
    """Capture what each flag actually delivers to the review call.

    Asserting on the kwargs rather than on rendered output: this is the seam every
    flag converges on, and it does not move when display formatting changes.
    """
    calls: list[dict[str, object]] = []

    class _Result:
        verdict = "PASS"
        recipe = None
        coverage_findings: tuple[object, ...] = ()

    def _fake(*args: object, **kwargs: object) -> _Result:
        calls.append({"args": args, **kwargs})
        return _Result()

    monkeypatch.setattr("squadron.cli.commands.review_pr._run_review_command", _fake)
    return calls


def _arm(patched_host: dict[str, object]) -> None:
    """Load the script the fake runner replays for one ``sq review pr`` invocation.

    One call beyond ``_resolve_and_fetch_script()``: ``assemble_pr_metadata`` asks the
    host for unresolved discussions, which ``sq pr show`` never does. Kept here rather
    than in that helper, which is deliberately scoped to what ``pr show`` calls.
    """
    holder = patched_host["script_holder"]
    script = _resolve_and_fetch_script()
    script.append((["gh", "api", "graphql"], _ok(_fixture("pr83-reviewthreads.json"))))
    holder["script"] = script  # type: ignore[index]


#: Every case here runs on the ``--no-tools`` path. The flags under test are
#: unit-level — does this option reach the review call — and the worktree lifecycle
#: they would otherwise drive is real git work covered against a real repository in
#: ``test_review_pr_worktree.py``. ``--no-tools`` itself is covered there too, by
#: ``test_no_tools_uses_checkout_alone_no_worktree``.
_PARITY_BASE = ["review", "pr", "83", "--no-tools"]


@pytest.mark.parametrize(
    ("flags", "kwarg", "expected"),
    [
        (["--model", "opus"], "model_flag", "opus"),
        (["--profile", "sdk"], "profile_flag", "sdk"),
        (["--no-save"], "no_save", True),
        ([], "no_save", False),
    ],
)
def test_flag_parity_reaches_the_review_call(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    captured_review: list[dict[str, object]],
    flags: list[str],
    kwarg: str,
    expected: object,
) -> None:
    """Each flag on `sq review pr` lands the same way it does on `sq review code`."""
    _arm(patched_host)
    result = cli_runner.invoke(app, [*_PARITY_BASE, *flags])

    assert captured_review, f"review was never invoked: {result.output}"
    assert captured_review[0][kwarg] == expected


@pytest.mark.parametrize(
    ("args", "expected"),
    [
        ([], CODE_REVIEW_RECIPE),
        (["--no-tools"], CODE_REVIEW_MODEL),
        (["--profile", "sdk"], CODE_REVIEW_MODEL),
        (["--model", "opus"], "opus"),
    ],
)
def test_a_pr_review_uses_the_code_review_default_unless_a_model_is_named(
    patched_host: dict[str, object],
    captured_review: list[dict[str, object]],
    cli_runner: CliRunner,
    monkeypatch: pytest.MonkeyPatch,
    args: list[str],
    expected: str,
) -> None:
    _arm(patched_host)
    # The worktree is real git work, covered in test_review_pr_worktree.py.
    worktree = SimpleNamespace(path=Path("/tmp/fake"))
    monkeypatch.setattr(ScratchWorktree, "__enter__", lambda _self: worktree)
    monkeypatch.setattr(ScratchWorktree, "__exit__", lambda *_args: None)
    cli_runner.invoke(app, ["review", "pr", "83", *args])
    assert [call["model_flag"] for call in captured_review] == [expected]


@pytest.fixture
def worktree_is_the_checkout(monkeypatch: pytest.MonkeyPatch, pr_review_repo: Path) -> Path:
    """The review runs in the checkout; the worktree is covered in test_review_pr_worktree.py."""
    worktree = SimpleNamespace(path=pr_review_repo)
    monkeypatch.setattr(ScratchWorktree, "__enter__", lambda _self: worktree)
    monkeypatch.setattr(ScratchWorktree, "__exit__", lambda *_args: None)
    return pr_review_repo


@pytest.mark.parametrize("source", ["--rules", "--rules-dir", "default_rules"])
def test_a_command_recipe_is_refused_the_callers_rules(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    patch_config_paths: dict[str, Path],
    worktree_is_the_checkout: Path,
    monkeypatch: pytest.MonkeyPatch,
    source: str,
) -> None:
    client = ScriptedClient(answered(findings=[])).install(monkeypatch)
    rules = worktree_is_the_checkout / "own"
    rules.mkdir()
    (rules / "python.md").write_text("Use tabs.\n")
    named = [source, str(rules if source == "--rules-dir" else rules / "python.md")]
    if source == "default_rules":
        set_config(*named)
    base = ["review", "pr", "83", "--no-save", "--model", RECIPE]
    base += [] if source == "default_rules" else named

    _arm(patched_host)
    refused = cli_runner.invoke(app, base)
    assert refused.exit_code == 1
    assert "would not get the rules" in refused.output
    assert client.options == []

    _arm(patched_host)
    suppressed = cli_runner.invoke(app, [*base, "--no-rules"])
    assert suppressed.exit_code == 0, suppressed.output
    assert len(client.queries) == 1


def test_a_command_recipe_s_review_file_claims_no_rules(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    patch_config_paths: dict[str, Path],
    worktree_is_the_checkout: Path,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    write_python_rule(worktree_is_the_checkout / ".claude" / "rules")
    ScriptedClient(answered(findings=[])).install(monkeypatch)
    reviews = tmp_path / "pr-reviews"
    _arm(patched_host)

    result = cli_runner.invoke(
        app, ["review", "pr", "83", "--model", RECIPE, "--reviews-dir", str(reviews)]
    )

    assert result.exit_code == 0, result.output
    (saved,) = reviews.glob("*.md")
    lines = saved.read_text(encoding="utf-8").splitlines()
    assert "projectRules: []" in lines and "rulesSource: none" in lines
    assert any(line.startswith(RAN_LINE) for line in lines)


def _pull_request_changes(repo: Path, *files: str) -> None:
    """Make the pull request's only change *files*."""
    # The fake GitHub config lies in the repository and is itself a config file.
    with (repo / ".git" / "info" / "exclude").open("a") as exclude:
        exclude.write("/gh/\n")
    run_test_git(repo, "reset", "-q", "--hard", "HEAD~1")
    commit_files(repo, *files)
    run_test_git(repo, "update-ref", local_ref("origin", 83, RefRole.HEAD), "HEAD")


def test_a_config_only_pull_request_is_reviewed_for_its_config(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    captured_review: list[dict[str, object]],
    pr_review_repo: Path,
) -> None:
    """A CI and dependency change was refused: the template hides every file in it."""
    lockfiles = ("uv.lock", "package-lock.json", "web/package-lock.json", "web/pnpm-lock.yaml")
    _pull_request_changes(
        pr_review_repo, "ci.yml", "pyproject.toml", "web/package.json", "CHANGELOG.md", *lockfiles
    )
    _arm(patched_host)

    result = cli_runner.invoke(app, [*_PARITY_BASE, "--no-save"])

    assert captured_review, f"review was never invoked: {result.output}"
    (call,) = captured_review
    template, args = call["template"], call["args"]
    assert isinstance(template, ReviewTemplate) and isinstance(args, tuple)
    hidden = template.diff_exclude_patterns or []
    # The prompt's git command and the reviewer's diff must leave out the same files.
    assert args[1]["diff_exclude_patterns"].split(",") == hidden
    shown = changed_paths(args[1]["diff"], str(pr_review_repo), hidden)
    assert shown == ["ci.yml", "pyproject.toml", "web/package.json"]


@pytest.mark.parametrize("changed", ["notes.md", "uv.lock", "package-lock.json"])
def test_a_command_recipe_makes_no_call_for_a_diff_with_nothing_to_review(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    worktree_is_the_checkout: Path,
    monkeypatch: pytest.MonkeyPatch,
    changed: str,
) -> None:
    _pull_request_changes(worktree_is_the_checkout, changed)
    client = ScriptedClient().install(monkeypatch)
    _arm(patched_host)

    result = cli_runner.invoke(app, ["review", "pr", "83", "--no-save", "--model", RECIPE])

    assert result.exit_code == 1 and "Error" in result.output
    assert client.options == []


def test_a_command_recipe_reviews_a_config_only_pull_request(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    worktree_is_the_checkout: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _pull_request_changes(worktree_is_the_checkout, "config.yaml")
    client = ScriptedClient(answered(findings=[])).install(monkeypatch)
    _arm(patched_host)

    result = cli_runner.invoke(app, ["review", "pr", "83", "--no-save", "--model", RECIPE])

    assert result.exit_code == 0, result.output
    assert len(client.queries) == 1


def test_no_rules_suppresses_rules_content(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    captured_review: list[dict[str, object]],
) -> None:
    """--no-rules suppresses rule injection entirely (parity with review_code)."""
    _arm(patched_host)
    result = cli_runner.invoke(app, [*_PARITY_BASE, "--no-rules", "--no-save"])

    assert captured_review, f"review was never invoked: {result.output}"
    assert None in captured_review[0]["args"]


def test_json_flag_selects_json_output(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    captured_review: list[dict[str, object]],
) -> None:
    """--json overrides --output, as on review_code."""
    _arm(patched_host)
    result = cli_runner.invoke(app, [*_PARITY_BASE, "--json", "--no-save"])

    assert captured_review, f"review was never invoked: {result.output}"
    assert "json" in captured_review[0]["args"]


def test_pr_review_no_longer_reports_persistence_unavailable(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    captured_review: list[dict[str, object]],
) -> None:
    """383 replaced 382's stub, so neither refusal wording can appear.

    This test asserted the opposite until this slice — that the run warned
    "PR review persistence is not yet available (383)". NOT_PERSISTABLE
    survives for the case it actually describes, a slice-less ``sq review
    code`` with nothing to name an artifact under (D8); a PR review always has
    a target and never reaches it.

    Runs *without* ``--no-save``, which is what makes the assertion able to
    fail. Under ``--no-save`` this asserted nothing: ``_resolve_save_outcome``
    returns SUPPRESSED before reaching the ``target is None`` branch, so 382's
    stub printed no refusal either and the test passed against the code it was
    meant to guard (383 review, F004). ``save_review_result`` is mocked because
    this suite's fake ``_Result`` carries only a verdict and cannot render an
    artifact; the real save, its location, and its filename are covered in
    ``test_review_pr_persistence.py``.
    """
    _arm(patched_host)
    with patch("squadron.cli.commands.review_pr.save_review_result") as save:
        save.return_value = Path("/tmp/github.com-ecorkran-squadron-83-review.code.md")
        result = cli_runner.invoke(app, _PARITY_BASE)

    assert "not yet available" not in result.output
    assert "383" not in result.output
    assert "slice identifier" not in result.output
    # The save was reached, so the absence above is the save path's silence
    # rather than a suppressed branch's.
    assert save.called, f"persistence was never attempted: {result.output}"


def test_a_failed_pr_save_reports_unsaved_and_exits_one(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    captured_review: list[dict[str, object]],
) -> None:
    """An unwritten review must never look like a written one (D5).

    The slice's success criteria name this case directly: a failed write
    reports UNSAVED with a non-zero exit and a message naming the path. Nothing
    drove it through the CLI until now — the resolver and the target were each
    unit-tested, but not the composition that reports the failure.
    """
    _arm(patched_host)
    with patch(
        "squadron.cli.commands.review_pr.save_review_result",
        side_effect=OSError("read-only filesystem"),
    ) as save:
        result = cli_runner.invoke(app, [*_PARITY_BASE, "--reviews-dir", "/nonexistent/place"])

    assert save.called, f"persistence was never attempted: {result.output}"
    assert result.exit_code == 1, result.output
    assert "/nonexistent/place" in result.output


_UNQUALIFIED = "pr-83-review.code.md"
_QUALIFIED = "pr-83-review.code.ecorkran-squadron.md"


@pytest.mark.parametrize(
    ("rule", "expected_name"),
    [
        (ReviewsDirRule.PROJECT, _UNQUALIFIED),
        (ReviewsDirRule.DEFAULT, _UNQUALIFIED),
        (ReviewsDirRule.CONFIG, _QUALIFIED),
        (ReviewsDirRule.FLAG, _QUALIFIED),
    ],
)
def test_each_reviews_dir_rule_decides_the_artifact_qualifier(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    captured_review: list[dict[str, object]],
    pr_review_repo: Path,
    tmp_path: Path,
    rule: ReviewsDirRule,
    expected_name: str,
) -> None:
    """The rule that chose the directory reaches ``PrTarget`` as ``qualify`` (slice 926, D1).

    Driven through the real command for every rule, so a wiring bug isolated to one
    rule — branching on ``rule == FLAG`` rather than ``repository_scoped`` — fails
    here. ``save_review_result`` is mocked because the fake ``_Result`` cannot render
    an artifact; the name is rebuilt from the directory and target it was handed.
    Config is patched in every case so an operator's real
    ``review.external_reviews_dir`` cannot pick the rule instead.
    """
    elsewhere = tmp_path / "elsewhere"
    home = tmp_path / "home"
    expected_dir = {
        ReviewsDirRule.PROJECT: pr_review_repo / REVIEWS_DIR,
        ReviewsDirRule.DEFAULT: home / ".config/squadron/reviews/github.com/ecorkran/squadron",
        ReviewsDirRule.CONFIG: elsewhere,
        ReviewsDirRule.FLAG: elsewhere,
    }[rule]
    if rule is ReviewsDirRule.PROJECT:
        (pr_review_repo / REVIEWS_DIR).mkdir(parents=True)
    configured = str(elsewhere) if rule is ReviewsDirRule.CONFIG else None
    flags = ["--reviews-dir", str(elsewhere)] if rule is ReviewsDirRule.FLAG else []

    _arm(patched_host)
    with (
        patch("squadron.review.reviews_dir.get_config", return_value=configured),
        patch("pathlib.Path.home", return_value=home),
        patch("squadron.cli.commands.review_pr.save_review_result") as save,
    ):
        save.return_value = expected_dir / expected_name
        result = cli_runner.invoke(app, [*_PARITY_BASE, *flags])

    assert save.called, f"persistence was never attempted: {result.output}"
    kwargs = save.call_args.kwargs
    assert kwargs["reviews_dir"] == expected_dir
    assert f"{kwargs['target'].filename_stem('code')}.md" == expected_name
    # Rich wraps at the terminal width, so a long tmp path can split the label.
    assert f"({rule})" in " ".join(result.output.split())


def test_resolution_produces_the_same_record_pr_show_would(
    cli_runner: CliRunner, patched_host: dict[str, object], tmp_path: Path
) -> None:
    """Target resolution through sq review pr matches sq pr show's own fixtures.

    The rest of the command (worktree creation, running the review) needs a real
    Claude agent and is exercised by test_review_action-style mocking in G.4/G.6 —
    this test only proves the shared resolve_and_fetch_pull_request path resolves
    identically for both commands, asserted via sq pr show --json against the same
    scripted responses.
    """
    holder = patched_host["script_holder"]
    holder["script"] = _resolve_and_fetch_script()  # type: ignore[index]

    result = cli_runner.invoke(app, ["pr", "show", "83", "--json"])

    assert result.exit_code == 0, result.output
    payload = json.loads(result.stdout)
    assert payload["record"]["number"] == 83
    assert payload["record"]["host"] == GITHUB
    assert payload["fetched"]["merge_base"] == MERGE_BASE
    assert (
        payload["fetched"]["diff_range"]
        == f"{payload['fetched']['base_ref']}...{payload['fetched']['head_ref']}"
    )


def test_the_review_artifact_carries_the_api_head_sha_when_the_pr_ref_lags() -> None:
    """The reviewed sha is the API head, never the stale pull-request ref's."""
    from squadron.cli.commands.review_pr import PrTarget
    from squadron.review.rules import RulesSource
    from tests.codehost.lagging_support import lagging_script, resolved_pr83

    api_head = "b67cf55495f01bc2da843d8f96c767a11770e330"
    runner = FakeProcessRunner(lagging_script(fallback_returns=api_head))
    cli, resolved = resolved_pr83(runner)

    fetched = cli.fetch_pull_request_refs(resolved, remote_name="origin", cwd="/repo")
    target = PrTarget(resolved.record, RulesSource.NONE, qualify=False)

    assert fetched.head_sha == api_head
    assert target.reviewed_sha() == api_head


# ---------------------------------------------------------------------------
# One line per code host failure (slice 934 D8, #186)
# ---------------------------------------------------------------------------


def _fail_proc(stderr: str, returncode: int = 1) -> ProcessResult:
    return ProcessResult(argv=(), returncode=returncode, stdout="", stderr=stderr)


def _arm_failed_base_fetch(patched_host: dict[str, object]) -> None:
    script = _resolve_and_fetch_script()
    script[3] = (["git", "fetch"], _fail_proc("no route to host"))
    script[4] = (["git", "rev-parse", "--verify"], _fail_proc(""))
    patched_host["script_holder"]["script"] = script  # type: ignore[index]


@pytest.mark.parametrize("flags", [[], ["-v"]])
def test_a_fetch_failure_prints_once_below_dash_vv(
    patched_host: dict[str, object], flags: list[str]
) -> None:
    _arm_failed_base_fetch(patched_host)

    result = CliRunner().invoke(app, ["review", "pr", "83", *flags])

    assert result.exit_code == 1
    assert result.stderr.count("could not fetch base from origin: no route to host") == 1
    assert "WARNING squadron.codehost.refs: fetch of base" not in result.stderr


def test_a_fetch_failure_also_shows_the_tagged_warning_at_dash_vv(
    patched_host: dict[str, object],
) -> None:
    _arm_failed_base_fetch(patched_host)

    result = CliRunner().invoke(app, ["review", "pr", "83", "-vv"])

    assert result.exit_code == 1
    assert "WARNING squadron.codehost.refs: fetch of base from origin failed" in result.stderr


def test_an_untagged_codehost_warning_still_shows_at_default_verbosity(
    patched_host: dict[str, object],
) -> None:
    advanced = "7" * 40
    script = _resolve_and_fetch_script()
    script[4] = (["git", "rev-parse", "--verify"], _ok(advanced))
    script.insert(
        5, (["git", "merge-base", "--is-ancestor", BASE_SHA], _fail_proc("fatal: bad object", 128))
    )
    patched_host["script_holder"]["script"] = script  # type: ignore[index]

    result = CliRunner().invoke(app, ["review", "pr", "83"])

    assert result.exit_code == 1
    assert "WARNING squadron.codehost.git_refs: could not test ancestry" in result.stderr


def test_a_lagging_ref_prints_the_adjustment_once_and_no_duplicate_warning(
    patched_host: dict[str, object], monkeypatch: pytest.MonkeyPatch
) -> None:
    from squadron.review.git_utils import EmptyScopeError

    pr_ref_sha = "8" * 40
    script = _resolve_and_fetch_script()
    script[5] = (["git", "rev-parse", "--verify"], _ok(pr_ref_sha))
    script[6:6] = [
        (["git", "cat-file", "-e"], _ok()),
        (["git", "merge-base", "--is-ancestor", pr_ref_sha, HEAD_SHA], _ok()),
        (["git", "update-ref"], _ok()),
    ]
    patched_host["script_holder"]["script"] = script  # type: ignore[index]

    def _stop(*_args: object, **_kwargs: object) -> None:
        raise EmptyScopeError("stop after the fetch")

    monkeypatch.setattr("squadron.cli.commands.review_pr.assert_reviewable_scope", _stop)

    result = CliRunner().invoke(app, ["review", "pr", "83"])

    stderr = " ".join(result.stderr.split())
    assert stderr.count(f"head: refs/pull/83/head lags; reviewed {HEAD_SHA[:7]}… present locally") == 1
    assert "lags the host API head" not in stderr


def test_a_fetch_timeout_is_rendered_not_a_traceback(patched_host: dict[str, object]) -> None:
    from squadron.core.process_runner import ProcessTimedOutError

    script = _resolve_and_fetch_script()
    script[3] = (["git", "fetch"], ProcessTimedOutError(["git", "fetch"], 300.0))
    patched_host["script_holder"]["script"] = script  # type: ignore[index]

    result = CliRunner().invoke(app, ["review", "pr", "83"])

    assert result.exit_code == 1
    assert result.exception is None or isinstance(result.exception, SystemExit)
    assert "Traceback" not in result.stderr
    assert result.stderr.count("host command exceeded 300.0s") == 1


def test_a_recipe_review_saves_once_through_the_persist_step(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """`sq review pr --model <recipe>` hands the review its save step, as `sq review code` does.

    The recipe flow runs the save before writing its record; the command's own
    ``persist.run`` afterwards must not save a second time.
    """

    class _Result:
        verdict = "PASS"
        recipe = None
        coverage_findings: tuple[object, ...] = ()

    calls: list[dict[str, object]] = []

    def _fake_recipe_run(*args: object, **kwargs: object) -> _Result:
        calls.append(kwargs)
        result = _Result()
        persist = kwargs["persist"]
        assert isinstance(persist, CliPersist)
        persist.run(result)  # type: ignore[arg-type]
        return result

    monkeypatch.setattr("squadron.cli.commands.review_pr._run_review_command", _fake_recipe_run)
    _arm(patched_host)
    with patch("squadron.cli.commands.review_pr.save_review_result") as save:
        save.return_value = Path("/tmp/pr-83-review.code.md")
        result = cli_runner.invoke(app, [*_PARITY_BASE, "--model", "haiku-line-pass"])

    assert calls, f"review was never invoked: {result.output}"
    assert calls[0]["model_flag"] == "haiku-line-pass"
    assert calls[0]["changed_files"], "the recipe needs the PR's changed files"
    assert save.call_count == 1
