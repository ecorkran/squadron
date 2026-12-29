"""Run the built-in P6 in the slice repository of ``merge_support`` (slice 204).

Every branch, checks, commit and review action is real. Only the model calls are scripted:
the text a dispatch would send, the reviewer's answer and the open check's judge. The slice
branch already has work, so P6 keeps it and starts at the first code review.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from squadron.pipeline.actions.branch import BranchAction
from squadron.pipeline.actions.checkpoint import CheckpointAction
from squadron.pipeline.actions.checks import ChecksAction
from squadron.pipeline.actions.commit import CommitAction
from squadron.pipeline.actions.dispatch import DispatchAction
from squadron.pipeline.actions.review import ReviewAction
from squadron.pipeline.control_params import ACCEPT_DECISION
from squadron.pipeline.executor import PipelineResult, StepResult, execute_pipeline
from squadron.pipeline.loader import load_pipeline
from squadron.pipeline.models import ActionContext, ActionResult
from squadron.pipeline.resolver import ResolvedModel
from squadron.pipeline.state import StateManager
from squadron.providers.base import ProfileName
from squadron.review.addressed.judge import JudgeLegResult
from squadron.review.addressed.models import (
    FindingOutcome,
    FindingRecord,
    FindingStatus,
    SettlingScreen,
)
from squadron.review.models import ReviewFinding, ReviewResult, Severity
from squadron.review.templates import ReviewTemplate
from tests.conftest import run_test_git
from tests.pipeline.actions.slice_review_support import reviewed
from tests.pipeline.merge_support import (
    SLICE,
    cf_client,
    configure_checks,
    python_check,
    slice_repo,
    subjects,
)

#: A built-in alias that needs no SDK session and names no recipe.
MODEL = "gpt54"
MERGE_LOOP = "merge"
MERGE_SUBJECT = f"merge: slice {SLICE} — Batch Foo"

#: What a scripted model does in the repository for one dispatch.
Work = Callable[[Path], object]


class Killed(BaseException):
    """The process died here: nothing after this point runs, and nothing is finalized."""


def failing(title: str = "the first defect", location: str = "slice.py:1") -> ReviewFinding:
    return ReviewFinding(
        severity=Severity.FAIL,
        title=title,
        description=f"{title} in detail",
        category="correctness",
        location=location,
        location_verified=True,
    )


def counted_check(log: Path) -> str:
    """A passing check command that writes a line with the ``*.py`` files it saw to ``log``."""
    seen = "' '.join(sorted(p.name for p in pathlib.Path('.').glob('*.py')))"
    return python_check(f"import pathlib; open('{log}', 'a').write({seen} + chr(10))")


def lines(log: Path) -> list[str]:
    """What ``counted_check`` wrote, one line per run; empty when it never ran."""
    return log.read_text(encoding="utf-8").splitlines() if log.exists() else []


@dataclass
class ReviewCall:
    """One call of the reviewer: the files its diff showed, and everything it was sent."""

    files: list[str]
    inputs: dict[str, str]


@dataclass
class P6Run:
    """One run of P6, started once and resumed as often as a test needs."""

    repo: Path
    runs_dir: Path
    params: dict[str, object] = field(default_factory=lambda: {})
    #: What each dispatch step does, one entry per call; after the last, nothing.
    work: dict[str, list[Work]] = field(default_factory=lambda: {})
    #: The reviewer's answer per call: findings, or an error it raises. After the last, PASS.
    reviews: list[Sequence[ReviewFinding] | Exception] = field(default_factory=lambda: [])
    prompts: dict[str, list[str]] = field(default_factory=lambda: {})
    review_calls: list[ReviewCall] = field(default_factory=lambda: [])
    run_id: str | None = None

    def __post_init__(self) -> None:
        self._definition = load_pipeline("P6")
        self._state = StateManager(runs_dir=self.runs_dir)

    async def start(self) -> PipelineResult:
        self.run_id = self._state.init_run("P6", self._run_params())
        return await self._execute(start_from=None)

    async def resume(self, *, accept: bool = False) -> PipelineResult:
        assert self.run_id is not None
        start_from = self._state.first_unfinished_step(self.run_id, self._definition)
        assert start_from is not None
        return await self._execute(start_from=start_from, accept=accept)

    def _run_params(self) -> dict[str, object]:
        base = {"slice": str(SLICE), "model": MODEL, "review-model": MODEL, "summary-model": MODEL}
        return {**base, "_project": "squadron", **self.params}

    async def _execute(self, *, start_from: str | None, accept: bool = False) -> PipelineResult:
        assert self.run_id is not None
        resolver = MagicMock()
        resolver.resolve_full.return_value = ResolvedModel("some-model", ProfileName.OPENAI)
        resolver.resolve.return_value = ("some-model", ProfileName.OPENAI)
        # One reviewer, never the default recipe: the recipe's calls are not scripted.
        resolver.cascade_candidates.return_value = [MODEL]
        iteration = self._state.resume_iteration_for(self.run_id, start_from) if start_from else 0
        with (
            patch("squadron.pipeline.actions.review.run_review_with_profile", self._review),
            patch("squadron.pipeline.actions.review_open_check.judge_residue", _judge),
            patch("squadron.pipeline.executor._connect_lazy_session", _no_session),
        ):
            result = await execute_pipeline(
                self._definition,
                {**self._run_params(), **({ACCEPT_DECISION: True} if accept else {})},
                resolver=resolver,
                cf_client=cf_client(),
                cwd=str(self.repo),
                run_id=self.run_id,
                start_from=start_from,
                start_from_iteration=iteration,
                observer=self._state.observer(self.run_id),
                runs_dir=self.runs_dir,
                _action_registry=self._actions(),
            )
        self._state.finalize(self.run_id, result)
        return result

    def _actions(self) -> dict[str, object]:
        return {
            "branch": BranchAction(),
            "checks": ChecksAction(),
            "checkpoint": CheckpointAction(),
            "commit": CommitAction(),
            "dispatch": _ScriptedDispatch(self),
            "review": ReviewAction(),
            **{name: _done(name) for name in ("cf-op", "devlog", "summary")},
        }

    async def _review(
        self, template: ReviewTemplate, inputs: dict[str, str], **_options: object
    ) -> ReviewResult:
        excluded = template.diff_exclude_patterns or []
        pathspecs = ["--", ".", *(f":!{pattern}" for pattern in excluded)]
        shown = run_test_git(self.repo, "diff", "--name-only", inputs["diff"], *pathspecs)
        self.review_calls.append(ReviewCall(shown.splitlines(), dict(inputs)))
        answer = self.reviews.pop(0) if self.reviews else ()
        if isinstance(answer, Exception):
            raise answer
        return reviewed(answer)


class _ScriptedDispatch(DispatchAction):
    """The dispatch action up to the model call, which records its prompt and does the work."""

    def __init__(self, run: P6Run) -> None:
        super().__init__()
        self._run = run

    async def _dispatch_via_agent(self, context: ActionContext) -> ActionResult:
        step = context.step_name
        self._run.prompts.setdefault(step, []).append(self._resolve_prompt(context).text)
        if work := self._run.work.get(step):
            work.pop(0)(self._run.repo)
        return ActionResult(success=True, action_type="dispatch", outputs={"response": "done"})


async def _judge(
    _context: ActionContext, *, residue: Sequence[FindingRecord], **_options: object
) -> JudgeLegResult:
    """The open check's judge, which finds every earlier finding fixed."""
    return JudgeLegResult(
        [
            FindingOutcome(record.finding_id, FindingStatus.ADDRESSED, SettlingScreen.JUDGE)
            for record in residue
        ]
    )


async def _no_session(*_args: object, **_kwargs: object) -> None:
    raise AssertionError("a scripted run must not connect a model session")


def _done(action_type: str) -> MagicMock:
    action = MagicMock()
    result = ActionResult(success=True, action_type=action_type, outputs={})
    action.execute = AsyncMock(return_value=result)
    return action


def loop_result(result: PipelineResult) -> StepResult:
    """The merge loop's result."""
    return next(step for step in result.step_results if step.step_name == MERGE_LOOP)


def merges(repo: Path) -> int:
    """How many merge commits the target has for the slice."""
    return subjects(repo, "main").count(MERGE_SUBJECT)


def merge_loop_run(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *commands: str
) -> P6Run:
    """The slice repository with ``commands`` as the target's configured checks, ready to run."""
    # Reviews read the design relative to the process's directory, as in a real project.
    monkeypatch.chdir(repo)
    # The range would otherwise ask the real Context Forge for the target.
    monkeypatch.setattr("squadron.review.git_utils.resolve_diff_base", MagicMock(return_value="main"))
    if commands:
        configure_checks(repo, *commands)
    slice_repo(repo)
    return P6Run(repo, tmp_path / "runs")
