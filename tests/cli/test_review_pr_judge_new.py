"""``sq review pr --post --judge`` on a new review (389).

``--no-tools`` tests run over the scripted host; the tools path runs real git in a
throwaway checkout. The review and judge calls are faked.
"""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from pathlib import Path

import pytest
from click.testing import Result
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.config.keys import REVIEW_PR_JUDGE_MODEL_KEY
from squadron.config.manager import unset_config
from squadron.review.models import ReviewFinding, ReviewResult, Severity
from squadron.review.parsers import verdict_from_findings
from tests.cli.pr_inline_support import (
    arm_from,
    finding,
    posted_summary,
    read_script,
    review_write,
    summary_update,
    summary_write,
)
from tests.cli.pr_judge_support import KEY_VARIABLE, JudgeHarness, configure_judge, judged_diff
from tests.cli.pr_post_support import arm, comments_page, fixture, ok, runner_of, stub_review_result
from tests.cli.pr_worktree_support import (
    HybridRunner,
    patch_host_with_hybrid_runner,
    pr_resolve_payload,
    rev_parse,
)
from tests.recipes.support import Scripted, decisions_text, provider_error, review_result

FAIL = finding("a fail", "src/a.py:1", Severity.FAIL)
CONCERN = finding("a false concern", "src/a.py:1")
NOTE = finding("a note", "src/a.py:1", Severity.NOTE)


@dataclass
class FakeReview:
    """Stands in for the review run, noting the directory each one was given."""

    findings: tuple[ReviewFinding, ...] = (FAIL, CONCERN, NOTE)
    cwds: list[str] = field(default_factory=list[str])

    def __call__(
        self, _type: str, inputs: dict[str, str], *_args: object, **_kwargs: object
    ) -> ReviewResult:
        self.cwds.append(inputs["cwd"])
        return stub_review_result(
            verdict=verdict_from_findings(list(self.findings)), findings=list(self.findings)
        )


@pytest.fixture
def review(monkeypatch: pytest.MonkeyPatch) -> FakeReview:
    fake = FakeReview()
    monkeypatch.setattr("squadron.cli.commands.review_pr._run_review_command", fake)
    return fake


@pytest.fixture
def out(tmp_path: Path) -> Path:
    return tmp_path / "saved"


@pytest.fixture
def scripted_repo(pr_review_repo: Path, judge_harness: JudgeHarness) -> Path:
    configure_judge(pr_review_repo)
    return pr_review_repo


def _args(out: Path, *extra: str) -> list[str]:
    return ["review", "pr", "83", "--no-tools", "--reviews-dir", str(out), "--post", "--judge", *extra]


def _saved(out: Path, suffix: str = "json") -> Path:
    (path,) = out.glob(f"pr-83-review.code*.{suffix}")
    return path


def _records(out: Path) -> list[Path]:
    return list(out.glob("pr-83-judge.*"))


def _flat(result: Result) -> str:
    return " ".join(result.output.split())


def _writes(patched_host: dict[str, object]) -> list[str | None]:
    return [call.stdin for call in runner_of(patched_host).write_calls()]


def _warnings(caplog: pytest.LogCaptureFixture) -> str:
    return "\n".join(r.getMessage() for r in caplog.records if r.levelno == logging.WARNING)


# --- the --no-tools path ---------------------------------------------------------------


def test_the_review_is_saved_before_the_judge_is_asked_in_a_worktree_of_its_own(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    judge_harness: JudgeHarness,
    scripted_repo: Path,
    review: FakeReview,
    out: Path,
) -> None:
    seen: list[list[Path]] = []
    judge_harness.call.on_call = lambda: seen.append(list(out.glob("pr-83-review.*")))
    judge_harness.answers("BLOCK", "DROP")
    arm(patched_host, *judged_diff(), *read_script(), *summary_write())

    result = cli_runner.invoke(app, _args(out, "--json"))

    assert result.exit_code == 2, result.output
    assert seen == [[_saved(out)]]
    assert len(judge_harness.created) == 1
    assert judge_harness.removed == judge_harness.created
    assert judge_harness.call.calls[0].cwd == str(judge_harness.created[0])
    assert "a false concern" not in posted_summary(patched_host)
    assert len(_records(out)) == 1


def test_a_dry_run_shows_what_dropping_the_same_ids_would_post(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    judge_harness: JudgeHarness,
    scripted_repo: Path,
    review: FakeReview,
    out: Path,
) -> None:
    judge_harness.answers("BLOCK", "DROP")
    arm(patched_host, *judged_diff(), *read_script())

    judged = cli_runner.invoke(app, _args(out, "--json", "--inline", "--dry-run"))
    judged_writes = _writes(patched_host)
    saved = _saved(out)
    ids = {f["summary"]: f["id"] for f in json.loads(saved.read_text())["structured_findings"]}
    arm_from(patched_host)
    dropped = cli_runner.invoke(
        app,
        ["review", "pr", "83", "--post", "--from", str(saved), "--inline", "--dry-run"]
        + ["--drop", ids["a false concern"]],
    )

    assert dropped.exit_code == 0, dropped.output
    assert "## Squadron review" in judged.stdout
    assert judged.stdout == dropped.stdout
    assert judged_writes == []
    assert "2 sorted: 1 block, 0 fix, 0 skip, 1 drop" in judged.stderr
    assert _records(out) == []


def test_a_fail_the_judge_drops_exits_zero_and_the_saved_file_keeps_fail(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    judge_harness: JudgeHarness,
    scripted_repo: Path,
    review: FakeReview,
    out: Path,
) -> None:
    review.findings = (FAIL, NOTE)
    judge_harness.answers("DROP")
    arm(patched_host, *judged_diff(), *read_script(), *summary_write())

    result = cli_runner.invoke(app, _args(out, "--json"))

    assert result.exit_code == 0, result.output
    assert "## Squadron review — PASS" in posted_summary(patched_host)
    assert json.loads(_saved(out).read_text())["verdict"] == "FAIL"


def test_an_incomplete_review_with_everything_dropped_is_unknown_and_exits_one(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    judge_harness: JudgeHarness,
    scripted_repo: Path,
    review: FakeReview,
    out: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr("squadron.review.postable_review.review_complete", lambda _result: False)
    judge_harness.answers("DROP", "DROP")
    arm(patched_host, *judged_diff(), *read_script(), *summary_write())

    result = cli_runner.invoke(app, _args(out))

    assert result.exit_code == 1, result.output
    assert "## Squadron review — UNKNOWN" in posted_summary(patched_host)


@pytest.mark.parametrize(
    ("extra", "suffix", "retry"),
    [(["--json"], "json", "--post --from"), ([], "md", "a retry is a new review")],
    ids=["json", "markdown"],
)
@pytest.mark.parametrize("findings", [(FAIL,), (CONCERN,)], ids=["fail", "concerns"])
def test_a_judge_failure_exits_one_and_posts_nothing(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    judge_harness: JudgeHarness,
    scripted_repo: Path,
    review: FakeReview,
    out: Path,
    caplog: pytest.LogCaptureFixture,
    extra: list[str],
    suffix: str,
    retry: str,
    findings: tuple[ReviewFinding, ...],
) -> None:
    review.findings = findings
    judge_harness.returns(provider_error())
    arm(patched_host, *judged_diff(), *read_script(), *summary_write())

    with caplog.at_level(logging.WARNING):
        result = cli_runner.invoke(app, _args(out, *extra))

    assert result.exit_code == 1, result.output
    assert _writes(patched_host) == []
    assert str(_saved(out, suffix)) in _warnings(caplog)
    assert retry in _warnings(caplog)


@pytest.mark.parametrize("save", ["suppressed", "failed"])
def test_an_unsaved_review_is_still_judged_and_posted(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    judge_harness: JudgeHarness,
    scripted_repo: Path,
    review: FakeReview,
    out: Path,
    caplog: pytest.LogCaptureFixture,
    monkeypatch: pytest.MonkeyPatch,
    save: str,
) -> None:
    def _fail(*_args: object, **_kwargs: object) -> Path:
        raise OSError("disk full")

    extra = ["--no-save"] if save == "suppressed" else []
    if save == "failed":
        monkeypatch.setattr("squadron.cli.commands.review_pr.save_review_result", _fail)
    review.findings = (CONCERN, NOTE)
    judge_harness.answers("DROP")
    arm(patched_host, *judged_diff(), *read_script(), *summary_write())

    with caplog.at_level(logging.WARNING):
        result = cli_runner.invoke(app, _args(out, *extra))

    assert result.exit_code == (0 if save == "suppressed" else 1), result.output
    assert "a false concern" not in posted_summary(patched_host)
    assert "Judge verdicts not saved" in _warnings(caplog)
    assert _records(out) == []


def test_a_posted_inline_review_leaves_the_dropped_finding_unthreaded(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    judge_harness: JudgeHarness,
    scripted_repo: Path,
    review: FakeReview,
    out: Path,
) -> None:
    judge_harness.answers("BLOCK", "DROP")
    arm(
        patched_host,
        *judged_diff(),
        *read_script(),
        *summary_write(),
        *review_write(),
        *summary_update(),
    )

    result = cli_runner.invoke(app, _args(out, "--inline"))

    assert result.exit_code == 2, result.output
    assert "a false concern" not in json.dumps(_writes(patched_host))


@pytest.mark.parametrize(
    ("alias", "key_value", "post"),
    [
        (None, "dummy", True),
        ("no-such-alias", "dummy", True),
        ("judge-lost", "dummy", True),
        ("judge-blind", "dummy", True),
        ("judge-ok", "", True),
        ("judge-ok", "dummy", False),
    ],
    ids=["unset", "unknown", "no-profile", "no-tools", "empty-key", "no-post"],
)
def test_an_unusable_judge_is_refused_before_the_review_is_paid_for(
    cli_runner: CliRunner,
    patched_host: dict[str, object],
    scripted_repo: Path,
    review: FakeReview,
    out: Path,
    monkeypatch: pytest.MonkeyPatch,
    alias: str | None,
    key_value: str,
    post: bool,
) -> None:
    if alias is None:
        unset_config(REVIEW_PR_JUDGE_MODEL_KEY, project=True, cwd=str(scripted_repo))
    else:
        configure_judge(scripted_repo, alias)
    monkeypatch.setenv(KEY_VARIABLE, key_value)
    args = _args(out) if post else [arg for arg in _args(out) if arg != "--post"]

    result = cli_runner.invoke(app, args)

    assert result.exit_code == 1, result.output
    assert patched_host["runner"] is None
    assert review.cwds == []


# --- the tools path: a real checkout and real worktrees --------------------------------


@pytest.fixture
def tools_host(
    real_checkout: Path,
    hosts_file: Path,
    judge_harness: JudgeHarness,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> HybridRunner:
    """PR #83 of the real checkout, scripted as far as a summary post."""
    configure_judge(real_checkout)
    monkeypatch.setattr("squadron.codehost.worktree._worktree_root", lambda: tmp_path / "worktrees")
    live_head = pr_resolve_payload(
        83, rev_parse(real_checkout, "main"), rev_parse(real_checkout, "feature/x")
    )
    return patch_host_with_hybrid_runner(
        monkeypatch,
        real_checkout,
        [
            (["gh", "api", "user"], ok(fixture("user.json"))),
            (["gh", "api", "--paginate"], ok(comments_page())),
            (["gh", "api", "graphql"], ok(live_head)),
            (["gh", "api", "-X", "POST"], ok(json.dumps({"id": 1, "html_url": "https://x/c1"}))),
        ],
    )


def _tools_args(checkout: Path, out: Path) -> list[str]:
    return [
        "review",
        "pr",
        "83",
        "--cwd",
        str(checkout),
        "--no-rules",
        "--reviews-dir",
        str(out),
        "--json",
        "--post",
        "--judge",
    ]


def _worktree_adds(host: HybridRunner) -> list[tuple[str, ...]]:
    return [argv for argv in host.calls if argv[:3] == ("git", "worktree", "add")]


def _posts(host: HybridRunner) -> list[tuple[str, ...]]:
    return [argv for argv in host.calls if argv[:4] == ("gh", "api", "-X", "POST")]


@pytest.mark.parametrize(
    ("outcome", "exit_code", "posts"),
    [
        (review_result([], raw=decisions_text(("F1", "BLOCK"), ("F2", "DROP"))), 2, 1),
        (provider_error(), 1, 0),
        (review_result([], raw="no decision here"), 1, 0),
    ],
    ids=["success", "provider-error", "no-decision"],
)
def test_the_judge_reads_the_reviews_worktree_which_is_removed_afterwards(
    cli_runner: CliRunner,
    tools_host: HybridRunner,
    judge_harness: JudgeHarness,
    real_checkout: Path,
    review: FakeReview,
    out: Path,
    outcome: Scripted,
    exit_code: int,
    posts: int,
) -> None:
    seen: list[list[Path]] = []
    judge_harness.call.on_call = lambda: seen.append(list(out.glob("pr-83-review.*")))
    judge_harness.returns(outcome)

    result = cli_runner.invoke(app, _tools_args(real_checkout, out))

    assert result.exit_code == exit_code, result.output
    assert len(_worktree_adds(tools_host)) == 1
    assert judge_harness.created == []
    (cwd,) = review.cwds
    assert judge_harness.call.calls[0].cwd == cwd
    assert seen == [[_saved(out)]]
    assert not Path(cwd).exists()
    assert len(_posts(tools_host)) == posts


def test_an_unexpected_error_from_the_judge_keeps_the_review_and_removes_the_worktree(
    cli_runner: CliRunner,
    tools_host: HybridRunner,
    judge_harness: JudgeHarness,
    real_checkout: Path,
    review: FakeReview,
    out: Path,
) -> None:
    judge_harness.returns(RuntimeError("boom"))

    result = cli_runner.invoke(app, _tools_args(real_checkout, out))

    assert isinstance(result.exception, RuntimeError), result.output
    assert _saved(out).exists()
    assert _posts(tools_host) == []
    assert not Path(review.cwds[0]).exists()
