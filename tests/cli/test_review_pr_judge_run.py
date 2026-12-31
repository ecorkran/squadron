"""``run_judge``: the worktree and review call the judge is given (389 D4).

A real checkout and real git; the review call is scripted.
"""

from __future__ import annotations

import logging
from collections.abc import Mapping, Sequence
from contextlib import AbstractContextManager, nullcontext
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pytest

from squadron.cli.commands import review_pr_judge
from squadron.codehost.models import FetchedRange, PullRequestRecord
from squadron.config.manager import set_config
from squadron.core.process_runner import ProcessResult, ProcessTimedOutError
from squadron.recipes.pr_judge import JudgeError, Judgement
from squadron.review.models import ReviewResult
from squadron.review.postable_review import PostableReview
from squadron.review.templates import ReviewTemplate
from tests.cli.pr_judge_support import JUDGE_MODEL, judge_finding, postable
from tests.cli.pr_post_support import fail, ok
from tests.cli.pr_worktree_support import GITHUB, HybridRunner, rev_parse, run_git
from tests.recipes.support import (
    Scripted,
    ScriptedReviewCall,
    decisions_text,
    provider_error,
    review_result,
)

HEAD_REF = "refs/pull/83/head"
CHANGED_PATHS = ("app.py", "CLAUDE.md")
WORKTREE_ADD = ("git", "worktree", "add")


@pytest.fixture(autouse=True)
def worktree_root(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Keep scratch worktrees out of the operator's own config directory."""
    root = tmp_path / "worktrees"
    monkeypatch.setattr("squadron.codehost.worktree._worktree_root", lambda: root)
    return root


class AddFailsRunner(HybridRunner):
    """A runner whose ``git worktree add`` fails or times out."""

    def __init__(self, *, times_out: bool) -> None:
        super().__init__([])
        self._times_out = times_out

    def run(
        self,
        argv: Sequence[str],
        *,
        cwd: str | None,
        timeout: float,
        env: Mapping[str, str] | None = None,
        stdin: str | None = None,
        replace_env: bool = False,
    ) -> ProcessResult:
        if tuple(argv[:3]) != WORKTREE_ADD:
            return super().run(argv, cwd=cwd, timeout=timeout, env=env, stdin=stdin)
        self.calls.append(tuple(argv))
        if self._times_out:
            raise ProcessTimedOutError(tuple(argv), timeout)
        return ProcessResult(argv=tuple(argv), returncode=128, stdout="", stderr="fatal: no")


@dataclass
class SeenCall:
    cwd: Path
    kwargs: dict[str, Any]
    inputs: dict[str, str]
    #: ``app.py`` as the worktree held it while the call was running.
    app_py: str


@dataclass
class RecordingCall:
    """The scripted review call, also noting what it was given and what it could read."""

    scripted: ScriptedReviewCall
    seen: list[SeenCall] = field(default_factory=list[SeenCall])

    async def __call__(
        self, template: ReviewTemplate, inputs: dict[str, str], **kwargs: Any
    ) -> ReviewResult:
        cwd = Path(inputs["cwd"])
        self.seen.append(SeenCall(cwd, kwargs, dict(inputs), (cwd / "app.py").read_text()))
        return await self.scripted(template, inputs, **kwargs)


class DiffRunner(HybridRunner):
    """A runner whose ``git diff`` gives the scripted outcome."""

    def __init__(self, outcome: ProcessResult | Exception) -> None:
        super().__init__([])
        self._outcome = outcome

    def run(
        self,
        argv: Sequence[str],
        *,
        cwd: str | None,
        timeout: float,
        env: Mapping[str, str] | None = None,
        stdin: str | None = None,
        replace_env: bool = False,
    ) -> ProcessResult:
        assert tuple(argv[:2]) == ("git", "diff")
        self.calls.append(tuple(argv))
        if isinstance(self._outcome, Exception):
            raise self._outcome
        return self._outcome


def _script(monkeypatch: pytest.MonkeyPatch, outcome: Scripted) -> RecordingCall:
    call = RecordingCall(ScriptedReviewCall({JUDGE_MODEL.alias: [outcome]}))
    monkeypatch.setattr(review_pr_judge, "run_review_with_profile", call)
    return call


def _block() -> ReviewResult:
    return review_result([], raw=decisions_text(("F1", "BLOCK")))


def _run(
    checkout: Path,
    runner: HybridRunner,
    review: PostableReview | None = None,
    *,
    worktree: Path | None = None,
) -> Judgement:
    base_sha = rev_parse(checkout, "main")
    head_sha = rev_parse(checkout, "feature/x")
    return review_pr_judge.run_judge(
        review if review is not None else postable(judge_finding("F001")),
        model=JUDGE_MODEL,
        runner=runner,
        record=PullRequestRecord(
            host=GITHUB,
            owner="acme",
            repository="widgets",
            number=83,
            base_ref="main",
            head_ref="feature/x",
            head_sha=head_sha,
            url=f"https://{GITHUB}/acme/widgets/pull/83",
        ),
        fetched=FetchedRange(
            base_ref="main",
            head_ref=HEAD_REF,
            base_sha=base_sha,
            head_sha=head_sha,
            merge_base=base_sha,
            diff_range=f"{base_sha}..{head_sha}",
            changed_paths=CHANGED_PATHS,
        ),
        checkout_cwd=str(checkout),
        fetch_submodules=True,
        worktree=worktree,
    )


def _adds(runner: HybridRunner) -> list[tuple[str, ...]]:
    return [argv for argv in runner.calls if argv[:3] == WORKTREE_ADD]


def test_the_call_reads_the_pr_head_and_takes_conventions_from_the_checkout(
    real_checkout: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    call = _script(monkeypatch, _block())

    judgement = _run(real_checkout, HybridRunner([]))

    assert list(judgement.sort.decisions) == ["F001"]
    (seen,) = call.seen
    assert seen.kwargs["convention_root"] == str(real_checkout)
    assert seen.kwargs["setting_sources_override"] == []
    assert seen.app_py == "value = 2\n"
    assert seen.cwd != real_checkout
    assert "+value = 2" in seen.inputs["change"]


@pytest.mark.parametrize(
    ("outcome", "expected"),
    [
        (_block(), nullcontext()),
        (provider_error(), pytest.raises(JudgeError, match="the judge call failed")),
        (review_result([], raw="nothing"), pytest.raises(JudgeError, match="decided none")),
    ],
    ids=["success", "provider-error", "no-decision"],
)
def test_the_scratch_worktree_is_gone_afterwards(
    real_checkout: Path,
    monkeypatch: pytest.MonkeyPatch,
    outcome: Scripted,
    expected: AbstractContextManager[object],
) -> None:
    call = _script(monkeypatch, outcome)
    runner = HybridRunner([])

    with expected:
        _run(real_checkout, runner)

    (seen,) = call.seen
    assert len(_adds(runner)) == 1
    assert not seen.cwd.exists()


def test_a_given_worktree_is_used_and_left_alone(
    real_checkout: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    given = tmp_path / "given"
    given.mkdir()
    (given / "app.py").write_text("given\n")
    call = _script(monkeypatch, _block())
    runner = HybridRunner([])

    _run(real_checkout, runner, worktree=given)

    (seen,) = call.seen
    assert seen.cwd == given
    assert (given / "app.py").exists()
    assert _adds(runner) == []


@pytest.mark.parametrize("times_out", [False, True], ids=["fails", "times-out"])
def test_no_worktree_is_a_judge_error_and_no_call(
    real_checkout: Path, monkeypatch: pytest.MonkeyPatch, times_out: bool
) -> None:
    call = _script(monkeypatch, _block())

    with pytest.raises(JudgeError, match="no worktree for the judge") as error:
        _run(real_checkout, AddFailsRunner(times_out=times_out))

    assert "--no-tools" not in str(error.value)
    assert call.seen == []


def test_nothing_to_judge_makes_no_worktree_and_no_call(
    real_checkout: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    call = _script(monkeypatch, _block())
    runner = HybridRunner([])

    judgement = _run(real_checkout, runner, postable(judge_finding("F001", "note")))

    assert judgement.sort.decisions == {}
    assert call.seen == []
    assert runner.calls == []


@pytest.mark.parametrize(
    ("outcome", "reason"),
    [
        (fail(128, stderr="fatal: bad object"), "failed: fatal: bad object"),
        (ProcessTimedOutError(("git", "diff"), 30.0), "exceeded 30.0s"),
        (ok("\n"), "is empty"),
    ],
    ids=["fails", "times-out", "empty"],
)
def test_no_diff_is_a_logged_judge_error_with_no_worktree_and_no_call(
    real_checkout: Path,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
    outcome: ProcessResult | Exception,
    reason: str,
) -> None:
    call = _script(monkeypatch, _block())
    runner = DiffRunner(outcome)

    with caplog.at_level(logging.WARNING), pytest.raises(JudgeError, match=reason) as error:
        _run(real_checkout, runner)

    assert [record.getMessage() for record in caplog.records] == [str(error.value)]
    assert len(runner.calls) == 1
    assert call.seen == []


@pytest.mark.parametrize(
    ("setting", "value"),
    [
        ("diff.external", "true"),
        ("color.diff", "always"),
        ("diff.noprefix", "true"),
        ("diff.upper.textconv", "tr a-z A-Z <"),
    ],
)
def test_the_operators_git_settings_do_not_change_the_diff_sent(
    real_checkout: Path, monkeypatch: pytest.MonkeyPatch, setting: str, value: str
) -> None:
    (real_checkout / ".git" / "info" / "attributes").write_text("*.py diff=upper\n")
    run_git(["config", setting, value], real_checkout)
    call = _script(monkeypatch, _block())

    _run(real_checkout, HybridRunner([]))

    (seen,) = call.seen
    lines = seen.inputs["change"].splitlines()
    assert "diff --git a/app.py b/app.py" in lines
    assert "+value = 2" in lines


@pytest.mark.parametrize("key", ["review.max_file_size_bytes", "review.max_total_injection_bytes"])
def test_the_checkouts_size_limits_cut_the_diff_and_name_the_file(
    real_checkout: Path, monkeypatch: pytest.MonkeyPatch, key: str
) -> None:
    set_config(key, "40", project=True, cwd=str(real_checkout))
    call = _script(monkeypatch, _block())

    _run(real_checkout, HybridRunner([]))

    (seen,) = call.seen
    assert "+value = 2" not in seen.inputs["change"]
    assert "app.py" in seen.inputs["change"]


def test_a_size_limit_that_is_no_number_is_a_judge_error(
    real_checkout: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    call = _script(monkeypatch, _block())
    monkeypatch.setattr("squadron.config.manager.get_config", lambda _key, cwd: "lots")

    with pytest.raises(JudgeError, match="must be an integer"):
        _run(real_checkout, HybridRunner([]))

    assert call.seen == []


def _commit(checkout: Path, files: dict[str, str], branch: str = "feature/x") -> None:
    """Commit *files* on *branch*, and leave the checkout on ``main``."""
    run_git(["checkout", "-q", branch], checkout)
    for name, text in files.items():
        (checkout / name).write_text(text)
    run_git(["add", "-A"], checkout)
    run_git(["commit", "-q", "-m", "more"], checkout)
    run_git(["checkout", "-q", "main"], checkout)


@pytest.mark.parametrize("setting", ["diff.context", "diff.interHunkContext"])
def test_the_operators_context_settings_do_not_widen_the_diff_sent(
    real_checkout: Path, monkeypatch: pytest.MonkeyPatch, setting: str
) -> None:
    lines = [f"line_{number} = 0\n" for number in range(60)]
    _commit(real_checkout, {"long.py": "".join(lines)}, "main")
    run_git(["checkout", "-q", "feature/x"], real_checkout)
    run_git(["merge", "-q", "--no-edit", "main"], real_checkout)
    lines[10], lines[40] = "line_10 = 1\n", "line_40 = 1\n"
    _commit(real_checkout, {"long.py": "".join(lines)})
    run_git(["config", setting, "400"], real_checkout)
    call = _script(monkeypatch, _block())

    _run(real_checkout, HybridRunner([]))

    (seen,) = call.seen
    assert "+line_10 = 1" in seen.inputs["change"]
    assert "line_25 = 0" not in seen.inputs["change"]


def test_files_hidden_from_the_reviewer_are_only_named_to_the_judge(
    real_checkout: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """A big fixture used to push the whole diff over the total limit (#478)."""
    _commit(real_checkout, {"fixture.json": '"fixture text"\n' * 100})
    set_config("review.max_total_injection_bytes", "1000", project=True, cwd=str(real_checkout))
    call = _script(monkeypatch, _block())

    _run(real_checkout, HybridRunner([]))

    (seen,) = call.seen
    change = seen.inputs["change"]
    assert "+value = 2" in change
    assert "fixture text" not in change
    assert "- fixture.json" in change
    assert "not shown" not in capsys.readouterr().err


def test_a_diff_with_only_hidden_files_is_shown(
    real_checkout: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run_git(["checkout", "-q", "feature/x"], real_checkout)
    run_git(["checkout", "-q", "main", "--", "app.py"], real_checkout)
    _commit(real_checkout, {"notes.md": "a note\n"})
    call = _script(monkeypatch, _block())

    _run(real_checkout, HybridRunner([]))

    (seen,) = call.seen
    assert "+a note" in seen.inputs["change"]


def test_a_diff_left_out_whole_is_said_on_the_terminal(
    real_checkout: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    set_config("review.max_total_injection_bytes", "40", project=True, cwd=str(real_checkout))
    _script(monkeypatch, _block())

    _run(real_checkout, HybridRunner([]))

    err = " ".join(capsys.readouterr().err.split())
    assert "The judge was not shown the diff" in err
    assert "review.max_total_injection_bytes" in err
