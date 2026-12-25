"""P4, P45 and P456 through a parent-conflict pause and resume (slice 438).

The shipped pipelines run on a throwaway repo. The loop, run state, git, the commit
action and the phase steps' checkpoint are real. Fakes stand in for review, dispatch,
cf-op and summary, and record what each call was given.
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass, replace
from itertools import count
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

from squadron.pipeline.actions import ActionType
from squadron.pipeline.actions.checkpoint import CheckpointAction
from squadron.pipeline.actions.commit import CommitAction
from squadron.pipeline.actions.review_outputs import latest_review
from squadron.pipeline.control_params import PARENT_CONFLICT_RULING
from squadron.pipeline.executor import ExecutionStatus
from squadron.pipeline.loader import load_pipeline
from squadron.pipeline.models import ActionContext, ActionResult, PipelineDefinition
from squadron.pipeline.pause_kind import CheckpointKind
from squadron.pipeline.run_document import checkpoint_document
from squadron.pipeline.state import StateManager
from squadron.pipeline.steps.phase import RULES_STEP_PARAM, ArtifactKind
from squadron.review.models import ReviewFinding, Severity, Verdict
from squadron.review.persistence import archive_existing_review
from tests.conftest import run_test_git
from tests.pipeline.conftest import STUB_FRONTMATTER, phase_artifact_cf_client
from tests.pipeline.parent_conflict_support import (
    conflict_finding,
    resume_recorded,
    review_result,
    run_recorded,
)

SLICE = 105
ARCH = "project-documents/user/architecture/100-arch.md"
TASK_FILE = "105-tasks.stub.md"
ARTIFACTS = {
    ArtifactKind.DESIGN: "project-documents/user/slices/105-slice.stub.md",
    ArtifactKind.TASKS: f"project-documents/user/tasks/{TASK_FILE}",
}
# Which artifact each review template reads.
REVIEWED = {"slice": ArtifactKind.DESIGN, "tasks": ArtifactKind.TASKS}
RULING = "The cap is checked before each step; the design follows the architecture."
_NONEXISTENT = Path("/nonexistent-438")


def _shipped(name: str) -> PipelineDefinition:
    """The shipped pipeline, not any project or user override on this machine."""
    return load_pipeline(name, project_dir=_NONEXISTENT, user_dir=_NONEXISTENT)


@dataclass(frozen=True)
class Call:
    """What one fake action call was given, copied at the time of the call."""

    action: ActionType
    params: dict[str, object]
    reviewed: ActionResult | None  # the latest review among the call's prior outputs


def _write(repo: Path, relative: str, text: str) -> None:
    path = repo / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class Fakes:
    """The four fake actions, one log of their calls, and the scripted reviewer.

    Each document's first two reviews are a FAIL tagged as contradicting the
    architecture: the writer's one round does not settle it. The tasks file's are too,
    so a tasks loop that asked about it would pause.
    """

    def __init__(self, repo: Path) -> None:
        self.repo = repo
        self.calls: list[Call] = []
        self._revisions = count(1)
        note = conflict_finding("Wording", Severity.CONCERN, conflicts_with=None)
        tagged = conflict_finding(conflicts_with=ARCH)
        self._script: dict[str, Iterator[tuple[Verdict, ReviewFinding | None]]] = {
            # The design's revised review leaves a note, so the loop's resolve step runs.
            "slice": iter([(Verdict.FAIL, tagged), (Verdict.FAIL, tagged), (Verdict.CONCERNS, note)]),
            "tasks": iter([(Verdict.FAIL, tagged), (Verdict.FAIL, tagged), (Verdict.PASS, None)]),
        }

    def registry(self) -> dict[str, object]:
        return {
            ActionType.REVIEW: self._fake(ActionType.REVIEW),
            ActionType.DISPATCH: self._fake(ActionType.DISPATCH),
            ActionType.CF_OP: self._fake(ActionType.CF_OP),
            ActionType.SUMMARY: self._fake(ActionType.SUMMARY),
            ActionType.CHECKPOINT: CheckpointAction(),
            ActionType.COMMIT: CommitAction(),
        }

    def _fake(self, action_type: ActionType) -> MagicMock:
        async def execute(context: ActionContext) -> ActionResult:
            reviewed = latest_review(list(context.prior_outputs.values()))
            self.calls.append(Call(action_type, dict(context.params), reviewed))
            if action_type == ActionType.REVIEW:
                return self._review(str(context.params["template"]))
            if action_type == ActionType.DISPATCH:
                self._revise(context.params, reviewed)
            return ActionResult(success=True, action_type=action_type, outputs={})

        action = MagicMock()
        action.execute = AsyncMock(side_effect=execute)
        return action

    def _review(self, template: str) -> ActionResult:
        verdict, finding = next(self._script[template])
        review_file = f"project-documents/user/reviews/{SLICE}-review.{template}.stub.md"
        # What the real review action does before it saves: keep the prior review.
        archive_existing_review(self.repo / review_file)
        _write(self.repo, review_file, f"---\ndocType: review\nverdict: {verdict.value}\n---\n")
        return review_result(
            *([finding] if finding else []),
            verdict=verdict,
            review_file=review_file,
            input_file=ARTIFACTS[REVIEWED[template]],
        )

    def _revise(self, params: dict[str, object], reviewed: ActionResult | None) -> None:
        """Write the phase's artifact, or the document the latest review read."""
        phase = params.get(RULES_STEP_PARAM)
        if phase is not None:
            target = ARTIFACTS[ArtifactKind(str(phase))]
        else:
            assert reviewed is not None, "a revise dispatch has a review to answer"
            target = str(reviewed.outputs["input_file"])
        _write(self.repo, target, f"{STUB_FRONTMATTER}revision {next(self._revisions)}\n")


@dataclass(frozen=True)
class Project:
    repo: Path
    runs: StateManager  # run state lives outside the repo


@pytest.fixture
def project(temp_git_repo: Path) -> Project:
    _write(temp_git_repo, ARCH, "# Architecture\n")
    run_test_git(temp_git_repo, "add", "-A")
    run_test_git(temp_git_repo, "commit", "-q", "-m", "the architecture")
    return Project(temp_git_repo, StateManager(runs_dir=temp_git_repo.parent / "runs"))


def _cf_client() -> MagicMock:
    cf_client = phase_artifact_cf_client(SLICE, ARTIFACTS[ArtifactKind.DESIGN], TASK_FILE)
    cf_client.get_config.return_value = ""  # no integration branch: the target is main
    return cf_client


async def _pause_then_resume(
    project: Project, definition: PipelineDefinition
) -> tuple[list[Call], list[Call], dict[str, object]]:
    """Run to the pause, then resume with the ruling.

    Returns the calls before the pause, the calls of the resume, and the paused run's
    ``checkpoint`` document.
    """
    fakes = Fakes(project.repo)
    registry = fakes.registry()
    run_id, paused = await run_recorded(
        project.runs,
        definition,
        registry,
        project.repo,
        params={"slice": str(SLICE)},
        cf_client=_cf_client(),
    )
    assert paused.status == ExecutionStatus.PAUSED, paused.step_results[-1].error
    document = checkpoint_document(project.runs.load(run_id), definition)
    assert document is not None
    before = list(fakes.calls)

    resumed = await resume_recorded(
        project.runs.runs_dir,
        run_id,
        definition,
        registry,
        project.repo,
        instructions=RULING,
        cf_client=_cf_client(),
    )
    assert resumed.status == ExecutionStatus.COMPLETED, resumed.step_results[-1].error
    return before, fakes.calls[len(before) :], document


def _of(calls: list[Call], action: ActionType) -> list[Call]:
    return [call for call in calls if call.action == action]


def _templates(calls: list[Call]) -> list[object]:
    return [call.params["template"] for call in _of(calls, ActionType.REVIEW)]


@pytest.mark.asyncio
async def test_p4_pauses_after_one_unsettled_revise_and_resumes_with_the_ruling(
    project: Project,
) -> None:
    before, resumed, document = await _pause_then_resume(project, _shipped("P4"))

    # Paused after the design, one revise round and its review, before a second revise.
    _design, first_revise = _of(before, ActionType.DISPATCH)
    assert first_revise.reviewed is not None and PARENT_CONFLICT_RULING not in first_revise.params
    assert _templates(before) == ["slice", "slice"]
    assert document["round"] == 2
    assert document["kind"] == CheckpointKind.PARENT_CONFLICT.value
    assert ARCH in str(document["question"])
    assert "Cost cap checked between steps" in str(document["question"])

    revise, review = resumed[:2]
    assert [revise.action, review.action] == [ActionType.DISPATCH, ActionType.REVIEW]
    assert revise.params[PARENT_CONFLICT_RULING] == RULING
    assert review.params[PARENT_CONFLICT_RULING] == RULING
    assert revise.reviewed is not None
    assert revise.reviewed.verdict == Verdict.FAIL.value
    assert revise.reviewed.outputs["review_file"] == document["review_file"]
    assert _templates(resumed) == ["slice"]  # one revise round
    resolve = _of(resumed, ActionType.DISPATCH)[1:]
    assert len(resolve) == 1  # the loop's resolve step ran, after the ruling's scope
    assert PARENT_CONFLICT_RULING not in resolve[0].params

    (summary,) = _of(resumed, ActionType.SUMMARY)
    assert PARENT_CONFLICT_RULING not in summary.params


def _through_revise_tasks(name: str) -> PipelineDefinition:
    """*name* up to and including its tasks loop.

    P456's implement and later steps read the same params as the tasks phase.
    """
    definition = _shipped(name)
    end = next(i for i, step in enumerate(definition.steps) if step.name == "revise-tasks")
    return replace(definition, steps=definition.steps[: end + 1])


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "definition",
    [_shipped("P45"), _through_revise_tasks("P456")],
    ids=lambda definition: definition.name,
)
async def test_the_ruling_stays_in_the_design_loop(
    project: Project, definition: PipelineDefinition
) -> None:
    before, resumed, document = await _pause_then_resume(project, definition)

    assert document["kind"] == CheckpointKind.PARENT_CONFLICT.value
    assert document["step"] == "revise-design"
    # The tasks phase and two tasks revise rounds ran after the design loop: the tasks
    # loop does not ask about the conflict its first two reviews repeat.
    assert _templates(resumed) == ["slice", "tasks", "tasks", "tasks"]
    # The design revise and resolve, then the tasks phase and its two revises.
    assert len(_of(resumed, ActionType.DISPATCH)) == 5

    given_the_ruling = [c for c in before + resumed if PARENT_CONFLICT_RULING in c.params]
    assert given_the_ruling == resumed[:2]
    assert [c.action for c in given_the_ruling] == [ActionType.DISPATCH, ActionType.REVIEW]
    assert given_the_ruling[1].params["template"] == "slice"
