"""A later review round through the executor: ``--max`` and resume (slice 954 D4).

The review action, the loop, run state and git are real. Only the reviewer, the judge and
the revise step are faked.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

import squadron.pipeline.steps.loop  # noqa: F401 — register the loop step type
from squadron.cli.commands.run import _resume_params  # pyright: ignore[reportPrivateUsage]
from squadron.pipeline.actions.commit import CommitAction
from squadron.pipeline.actions.review import ReviewAction
from squadron.pipeline.actions.review_rounds import RANGE_END_KEY
from squadron.pipeline.executor import ExecutionStatus, PipelineResult, execute_pipeline
from squadron.pipeline.models import ActionContext, ActionResult, PipelineDefinition, StepConfig
from squadron.pipeline.resolver import ResolvedModel
from squadron.pipeline.review_revise import build_review_revise_definition
from squadron.pipeline.state import StateManager
from squadron.review.addressed.judge import JudgeLegResult
from squadron.review.addressed.models import FindingOutcome, FindingStatus, SettlingScreen
from squadron.review.models import ReviewFinding, ReviewResult, Verdict, VerdictSource
from squadron.review.templates import BuiltinReviewTemplate
from tests.conftest import run_test_git
from tests.pipeline.actions.round_scope_support import (
    add_untouched_file,
    inside_finding,
    outside_finding,
)
from tests.pipeline.conftest import phase_artifact_cf_client
from tests.pipeline.parent_conflict_support import LOOP_STEP

# These tests mock the single-model review call.
pytestmark = pytest.mark.usefixtures("single_reviewer_code_default")

_REVIEW = "squadron.pipeline.actions.review.run_review_with_profile"
_JUDGE = "squadron.pipeline.actions.review_open_check.judge_residue"
_SLICE = 105
_APP = "src/app.py"


def _git(repo: Path, *args: str) -> str:
    return run_test_git(repo, *args).strip()


@pytest.fixture
def slice_repo(temp_git_repo: Path) -> Path:
    """``main`` with ``src/app.py`` and ``src/other.py``, and the slice's branch with a change."""
    repo = temp_git_repo
    (repo / "src").mkdir()
    (repo / _APP).write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")
    add_untouched_file(repo)
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "base")
    _git(repo, "checkout", "-q", "-b", f"{_SLICE}-slice.stub")
    (repo / _APP).write_text("def add(a, b):\n    return a - b\n", encoding="utf-8")
    _git(repo, "commit", "-qam", "slice work")
    return repo


class _Reviewer:
    """Scripted reviewer: one result per call; records the inputs each call got."""

    def __init__(self, *results: list[ReviewFinding]) -> None:
        self._results = iter(results)
        self.inputs: list[dict[str, str]] = []

    async def __call__(self, template: object, inputs: dict[str, str], **_kw: object) -> ReviewResult:
        self.inputs.append(dict(inputs))
        findings = next(self._results)
        return ReviewResult(
            verdict=Verdict.CONCERNS if findings else Verdict.PASS,
            findings=findings,
            raw_output="raw",
            template_name="code",
            input_files={},
            model="claude-sonnet-4-20250514",
            verdict_source=VerdictSource.STATED,
        )


def _judge(status: FindingStatus) -> AsyncMock:
    outcome = FindingOutcome("F001", status, SettlingScreen.JUDGE)
    return AsyncMock(return_value=JudgeLegResult(outcomes=[outcome]))


@contextmanager
def _models(reviewer: _Reviewer, judge: AsyncMock) -> Iterator[None]:
    with patch(_REVIEW, reviewer), patch(_JUDGE, judge):
        yield


def _resolver() -> MagicMock:
    resolver = MagicMock()
    resolver.resolve_full.return_value = ResolvedModel("claude-sonnet-4-20250514", None)
    return resolver


def _revise(repo: Path) -> MagicMock:
    """A revise step that changes the code and commits it; each call writes new text."""

    async def revise(_context: ActionContext) -> ActionResult:
        commits = _git(repo, "rev-list", "--count", "HEAD")
        (repo / _APP).write_text(f"def add(a, b):\n    return a + b + {commits}\n", encoding="utf-8")
        _git(repo, "commit", "-qam", "revise")
        return ActionResult(success=True, action_type="dispatch", outputs={})

    action = MagicMock()
    action.execute = AsyncMock(side_effect=revise)
    return action


def _registry(repo: Path, **extra: object) -> dict[str, object]:
    return {"review": ReviewAction(), "dispatch": _revise(repo), **extra}


def _review_file(result: ActionResult) -> str:
    return Path(str(result.outputs["review_file"])).read_text(encoding="utf-8")


async def _run_max(
    repo: Path,
    tmp_path: Path,
    reviewer: _Reviewer,
    judge: AsyncMock,
    dispatch: MagicMock | None = None,
) -> PipelineResult:
    """The definition ``sq review code --max`` builds from P6, run over *repo*."""
    definition = build_review_revise_definition(BuiltinReviewTemplate.CODE)
    params: dict[str, object] = {
        key: value for key, value in definition.params.items() if value != "required"
    } | {"slice": str(_SLICE), "review-model": "fake-reviewer", "max-revisions": "2"}
    cf_client = phase_artifact_cf_client(_SLICE, f"{_SLICE}-slice.stub.md", f"{_SLICE}-tasks.stub.md")
    cf_client.get_config.return_value = ""
    runs_dir = tmp_path / "runs"
    run_id = StateManager(runs_dir=runs_dir).init_run(definition.name, params)
    registry = _registry(repo, commit=CommitAction())
    if dispatch is not None:
        registry["dispatch"] = dispatch
    with _models(reviewer, judge):
        return await execute_pipeline(
            definition,
            params,
            resolver=_resolver(),
            cf_client=cf_client,
            cwd=str(repo),
            run_id=run_id,
            runs_dir=runs_dir,
            _action_registry=registry,
        )


@pytest.mark.asyncio
async def test_the_max_definition_runs_a_first_review_then_a_later_round(
    slice_repo: Path, tmp_path: Path, patch_config_paths: dict[str, Path]
) -> None:
    # Round 0 raises one finding inside the change and one outside it; round 1 raises none.
    reviewer = _Reviewer([inside_finding("a defect"), outside_finding()], [])
    judge = _judge(FindingStatus.ADDRESSED)

    result = await _run_max(slice_repo, tmp_path, reviewer, judge)

    assert result.status == ExecutionStatus.COMPLETED, result
    first = result.step_results[0].action_results[0]
    # Change 1: the finding outside the change is in the table, not in the findings.
    assert [f["summary"] for f in first.findings] == ["a defect"]  # type: ignore[index]
    # The later round saved over the first review's file and archived it.
    first_file = Path(str(first.outputs["review_file"]))
    first_text = (first_file.parent / "archive" / first_file.name).read_text(encoding="utf-8")
    assert "## Outside the change" in first_text
    assert "Earlier findings" not in first_text
    [later] = [r for r in result.step_results[1].action_results if r.action_type == "review"]
    assert "Earlier findings" in _review_file(later)
    first_end = first.metadata[RANGE_END_KEY]

    assert len(reviewer.inputs) == 2
    first_inputs, later_inputs = reviewer.inputs
    assert "earlier_findings" not in first_inputs
    # The later round reviews only what the revise changed.
    start, _, end = later_inputs["diff"].partition("..")
    assert start == first_end
    # Round 0's review file is uncommitted, so the range ends at a snapshot of the working tree
    # (#395): a tree holding the revised code.
    assert _git(slice_repo, "show", f"{end}:{_APP}") == (slice_repo / _APP).read_text().strip()
    assert "a defect" in later_inputs["earlier_findings"]
    assert result.step_results[1].iteration == 1
    assert judge.call_count == 1


@pytest.mark.asyncio
async def test_a_round_with_no_reviewable_change_exits_by_the_verdict(
    slice_repo: Path, tmp_path: Path, patch_config_paths: dict[str, Path]
) -> None:
    reviewer = _Reviewer([inside_finding("a defect")])
    judge = _judge(FindingStatus.ADDRESSED)
    nothing = MagicMock()
    nothing.execute = AsyncMock(
        return_value=ActionResult(success=True, action_type="dispatch", outputs={})
    )

    result = await _run_max(slice_repo, tmp_path, reviewer, judge, nothing)

    # The revise changed nothing, so the round had no file to review: one reviewer call in all.
    # The finding is carried through both rounds, and the loop ends on that verdict: at its
    # last round P6 accepts a CONCERNS review.
    assert len(reviewer.inputs) == 1
    assert judge.call_count == 0
    assert result.status == ExecutionStatus.COMPLETED, result
    assert result.step_results[1].iteration == 2
    last = [r for r in result.step_results[1].action_results if r.action_type == "review"][-1]
    assert last.verdict == Verdict.CONCERNS.value
    assert "No reviewer was called" in _review_file(last)


# --- resume ------------------------------------------------------------------------


# A review step takes no ``diff``; it reads the run's param of that name.
_RUN_PARAMS: dict[str, object] = {"diff": f"main..{_SLICE}-slice.stub"}


def _paused_definition() -> PipelineDefinition:
    review: dict[str, object] = {
        "template": "code",
        "round_scope": "changes",
    }
    return PipelineDefinition(
        name="later-round-resume",
        description="t",
        params={},
        steps=[
            StepConfig(step_type="review", name="first-review", config=dict(review)),
            StepConfig(
                step_type="loop",
                name=LOOP_STEP,
                config={
                    "max": 2,
                    "until": "review.pass",
                    "on_exhaust": "checkpoint",
                    "steps": [{"dispatch": {}}, {"review": dict(review)}],
                },
            ),
        ],
    )


async def _execute(
    definition: PipelineDefinition,
    repo: Path,
    runs_dir: Path,
    run_id: str,
    registry: dict[str, object],
    **resume: Any,
) -> PipelineResult:
    sm = StateManager(runs_dir=runs_dir)
    return await execute_pipeline(
        definition,
        resume.pop("params", dict(_RUN_PARAMS)),
        resolver=_resolver(),
        cf_client=MagicMock(),
        cwd=str(repo),
        run_id=run_id,
        runs_dir=runs_dir,
        observer=sm.observer(run_id),
        _action_registry=registry,
        **resume,
    )


@pytest.mark.asyncio
async def test_a_resumed_review_is_a_later_round_from_the_range_end_in_run_state(
    slice_repo: Path, tmp_path: Path, patch_config_paths: dict[str, Path]
) -> None:
    definition = _paused_definition()
    runs_dir = tmp_path / "runs"
    sm = StateManager(runs_dir=runs_dir)
    run_id = sm.init_run(definition.name, dict(_RUN_PARAMS))

    # Round 0 raises a finding; the judge calls it unaddressed in rounds 1 and 2, so the loop
    # runs out at its second round. A loop resumed above round 1 gets its earlier rounds back.
    first = _Reviewer([inside_finding("a defect")], [], [])
    with _models(first, _judge(FindingStatus.UNADDRESSED)):
        paused = await _execute(definition, slice_repo, runs_dir, run_id, _registry(slice_repo))
    sm.finalize(run_id, paused)
    assert paused.status == ExecutionStatus.PAUSED, paused
    paused_review = paused.step_results[1].action_results[-1]
    paused_end = paused_review.metadata[RANGE_END_KEY]
    assert paused_end == _git(slice_repo, "rev-parse", "HEAD")

    state = sm.load(run_id)
    start_from = sm.first_unfinished_step(run_id, definition)
    assert start_from is not None
    resumed = _Reviewer([])
    with _models(resumed, _judge(FindingStatus.ADDRESSED)):
        result = await _execute(
            definition,
            slice_repo,
            runs_dir,
            run_id,
            _registry(slice_repo),
            params=_resume_params(state, definition, start_from, None, None),
            start_from=start_from,
            start_from_iteration=sm.resume_iteration_for(run_id, start_from),
        )

    assert result.status == ExecutionStatus.COMPLETED, result
    [later] = resumed.inputs
    assert later["diff"] == f"{paused_end}..{_git(slice_repo, 'rev-parse', 'HEAD')}"
    assert "a defect" in later["earlier_findings"]
