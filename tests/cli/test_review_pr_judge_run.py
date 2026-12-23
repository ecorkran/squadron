"""``run_judge``: the worktree and review call the judge is given (389 D4).

A real checkout and real git; the review call is scripted.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from contextlib import AbstractContextManager, nullcontext
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pytest

from squadron.cli.commands import review_pr_judge
from squadron.codehost.models import FetchedRange, PullRequestRecord
from squadron.core.process_runner import ProcessResult, ProcessTimedOutError
from squadron.recipes.pr_judge import JudgeError, Judgement
from squadron.review.models import ReviewResult
from squadron.review.postable_review import PostableReview
from squadron.review.templates import ReviewTemplate
from tests.cli.pr_judge_support import JUDGE_MODEL, judge_finding, postable
from tests.cli.pr_worktree_support import GITHUB, HybridRunner, rev_parse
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


def _script(monkeypatch: pytest.MonkeyPatch, outcome: Scripted) -> RecordingCall:
    call = RecordingCall(ScriptedReviewCall({JUDGE_MODEL.alias: [outcome]}))
    monkeypatch.setattr(review_pr_judge, "run_review_with_profile", call)
    return call


def _keep() -> ReviewResult:
    return review_result([], raw=decisions_text(("F1", "KEEP")))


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
        worktree=worktree,
    )


def _adds(runner: HybridRunner) -> list[tuple[str, ...]]:
    return [argv for argv in runner.calls if argv[:3] == WORKTREE_ADD]


def test_the_call_reads_the_pr_head_and_takes_conventions_from_the_checkout(
    real_checkout: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    call = _script(monkeypatch, _keep())

    judgement = _run(real_checkout, HybridRunner([]))

    assert list(judgement.decisions) == ["F001"]
    (seen,) = call.seen
    assert seen.kwargs["convention_root"] == str(real_checkout)
    assert seen.kwargs["setting_sources_override"] == []
    assert seen.app_py == "value = 2\n"
    assert seen.cwd != real_checkout
    assert seen.inputs["changed_files"] == "app.py\nCLAUDE.md"


@pytest.mark.parametrize(
    ("outcome", "expected"),
    [
        (_keep(), nullcontext()),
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
    call = _script(monkeypatch, _keep())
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
    call = _script(monkeypatch, _keep())

    with pytest.raises(JudgeError, match="no worktree for the judge") as error:
        _run(real_checkout, AddFailsRunner(times_out=times_out))

    assert "--no-tools" not in str(error.value)
    assert call.seen == []


def test_nothing_to_judge_makes_no_worktree_and_no_call(
    real_checkout: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    call = _script(monkeypatch, _keep())
    runner = HybridRunner([])

    judgement = _run(real_checkout, runner, postable(judge_finding("F001", "note")))

    assert judgement.decisions == {}
    assert call.seen == []
    assert runner.calls == []
