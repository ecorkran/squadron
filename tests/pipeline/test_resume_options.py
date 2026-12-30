"""The ways to continue a run (slice 481 D1, D2)."""

from __future__ import annotations

from pathlib import Path

import pytest

from squadron.pipeline.batch_report import BatchItemRecord, BatchReport, ItemOutcome
from squadron.pipeline.executor import ExecutionStatus
from squadron.pipeline.owned_record import RUNNING_STATUS
from squadron.pipeline.pause_kind import CheckpointKind, checkpoint_kind
from squadron.pipeline.resume_options import PAUSE_OFFERS, ResumeAction, ResumeOption, resume_options
from squadron.pipeline.run_liveness import RunLiveness
from squadron.pipeline.run_resume import DefinitionCache, resolve_resume, run_definition_loader
from squadron.pipeline.state import RunState, StateManager
from tests.pipeline.pause_support import (
    WORK_STEP,
    action,
    capped_result,
    executed_run,
    over_limit_run,
    paused_run,
    project_directory,
    single,
    with_later_step,
    write_definition,
)
from tests.pipeline.run_listing_support import (
    SECOND_EACH_STEP,
    completed_batch_run,
    definition_loader,
    fail_at,
    write_batch_pipeline,
)

ANSWER = ("answer", "--instructions", None, '--instructions "<answer>"')
RESUME = ("resume", None, None, "")
ACCEPT = ("accept", "--decision", "accept", "--decision accept")
RETRY = ("retry_flagged", "--flagged", None, "--flagged")
PLAIN = [(RESUME, "Resume the run")]

#: D2 of the design, for the runs of ``paused_run``.
OFFERED = {
    CheckpointKind.AGENT_QUESTION: [
        (ANSWER, "Answer the agent"),
        (RESUME, "Send the agent back without an answer"),
    ],
    CheckpointKind.PARENT_CONFLICT: [
        (ANSWER, "Give a ruling and run the round"),
        (RESUME, "Run the round without a ruling"),
        (ACCEPT, "Accept the document as is"),
    ],
    CheckpointKind.NOT_CONVERGING: [
        (RESUME, "Run one more round anyway"),
        (ACCEPT, "Accept the document as is"),
    ],
    CheckpointKind.LOOP_EXHAUSTED: [
        (RESUME, "Run the last round again"),
        (ACCEPT, "Accept the last result and continue"),
    ],
    CheckpointKind.USAGE_LIMIT: [(RESUME, "Resume after the limit resets")],
    CheckpointKind.AWAITS_HUMAN: [(RESUME, "Resume once the blocker is resolved")],
    CheckpointKind.INTERACTIVE_CHECKPOINT: [(RESUME, "Resume and answer the checkpoint at a terminal")],
    CheckpointKind.OTHER: PLAIN,
}


@pytest.fixture
def sm(tmp_path: Path) -> StateManager:
    return StateManager(runs_dir=tmp_path / "runs")


def _options(
    sm: StateManager, state: RunState, liveness: RunLiveness | None = None
) -> list[ResumeOption] | None:
    cache = DefinitionCache(run_definition_loader(None))
    resume, _ = resolve_resume(state, sm.runs_dir, cache, BatchReport.load, liveness)
    return resume_options(state, resume)


def _shown(
    run_id: str, options: list[ResumeOption] | None
) -> list[tuple[tuple[str, str | None, str | None, str], str]]:
    assert options is not None
    prefix = f"sq run --resume {run_id}"
    assert all(o.command.startswith(prefix) for o in options)
    return [
        (
            (o.action.value, o.argument, o.value, o.command.removeprefix(prefix).strip()),
            o.description,
        )
        for o in options
    ]


def _orphaned(state: RunState) -> RunState:
    """*state* resumed, and killed before another step was recorded."""
    return state.model_copy(update={"status": RUNNING_STATUS})


def test_every_kind_of_pause_has_an_entry() -> None:
    assert set(PAUSE_OFFERS) == set(CheckpointKind) == set(OFFERED)


@pytest.mark.parametrize("kind", list(CheckpointKind))
def test_a_paused_run_offers_what_its_kind_allows(sm: StateManager, kind: CheckpointKind) -> None:
    run_id, _ = paused_run(sm, kind)
    state = sm.load(run_id)

    options = _options(sm, state)

    assert checkpoint_kind(state) is kind
    assert _shown(run_id, options) == OFFERED[kind]
    assert options is not None
    terminal = kind is CheckpointKind.INTERACTIVE_CHECKPOINT
    assert {o.needs_terminal for o in options} == {terminal}


def test_a_document_has_the_six_fields(sm: StateManager) -> None:
    run_id, _ = paused_run(sm, CheckpointKind.LOOP_EXHAUSTED)
    options = _options(sm, sm.load(run_id))

    assert options is not None
    assert options[1].document() == {
        "action": "accept",
        "argument": "--decision",
        "value": "accept",
        "needs_terminal": False,
        "description": "Accept the last result and continue",
        "command": f"sq run --resume {run_id} --decision accept",
    }


def test_accept_is_only_for_a_loop_step(sm: StateManager) -> None:
    run_id, _ = paused_run(sm, CheckpointKind.LOOP_EXHAUSTED)
    state = sm.load(run_id)
    state.completed_steps[-1].step_type = "phase"

    options = _options(sm, state)

    assert checkpoint_kind(state) is CheckpointKind.LOOP_EXHAUSTED
    assert options is not None
    assert [o.action for o in options] == [ResumeAction.RESUME]


def test_an_over_limit_document_offers_nothing(sm: StateManager) -> None:
    run_id, _ = over_limit_run(sm)
    state = sm.load(run_id)

    assert _options(sm, state) == []
    assert _options(sm, _orphaned(state), RunLiveness.ORPHANED) == []


class TestRunsThatDied:
    def test_while_answering_a_question_still_owes_the_answer(self, sm: StateManager) -> None:
        run_id, _ = paused_run(sm, CheckpointKind.AGENT_QUESTION)
        options = _options(sm, _orphaned(sm.load(run_id)), RunLiveness.ORPHANED)

        assert _shown(run_id, options) == OFFERED[CheckpointKind.AGENT_QUESTION]

    @pytest.mark.parametrize("recorded", [True, False])
    @pytest.mark.parametrize("kind", [CheckpointKind.AGENT_QUESTION, CheckpointKind.PARENT_CONFLICT])
    def test_in_a_later_step_just_resumes(
        self, sm: StateManager, kind: CheckpointKind, recorded: bool
    ) -> None:
        run_id, definition = paused_run(sm, kind)
        write_definition(project_directory(sm), with_later_step(definition, "later"))
        state = _orphaned(sm.load(run_id))
        done = state.completed_steps[-1].model_copy(update={"status": ExecutionStatus.COMPLETED.value})
        state.completed_steps.append(done)
        if recorded:
            failed = {"step_name": "later", "status": ExecutionStatus.FAILED.value}
            state.completed_steps.append(done.model_copy(update=failed))

        assert _shown(run_id, _options(sm, state, RunLiveness.ORPHANED)) == PLAIN

    def test_with_no_earlier_pause_just_resumes_unless_it_may_still_work(
        self, sm: StateManager
    ) -> None:
        definition = single(WORK_STEP, "work")
        write_definition(project_directory(sm), definition)
        directory = str(project_directory(sm))
        state = sm.load(sm.init_run(definition.name, {}, working_directory=directory))

        assert _shown(state.run_id, _options(sm, state, RunLiveness.ORPHANED)) == PLAIN
        assert _options(sm, state, RunLiveness.STALE) is None


class TestFailedRuns:
    def _capped(self, sm: StateManager) -> RunState:
        registry: dict[str, object] = {"work": action([capped_result()])}
        run_id, _ = executed_run(sm, single(WORK_STEP, "work"), registry)
        return sm.load(run_id)

    def test_a_cost_cap_says_what_a_resume_spends(self, sm: StateManager) -> None:
        state = self._capped(sm)

        assert state.status == ExecutionStatus.FAILED.value
        expected = [(RESUME, "Resume and spend up to the cost cap again")]
        assert _shown(state.run_id, _options(sm, state)) == expected

    def test_a_git_fault_after_a_cost_cap_just_resumes(self, sm: StateManager) -> None:
        state = self._capped(sm).model_copy(update={"halt_message": "git is broken"})

        assert _shown(state.run_id, _options(sm, state)) == PLAIN

    def test_any_other_failure_just_resumes(self, sm: StateManager) -> None:
        definition = single(WORK_STEP, "work")
        write_definition(project_directory(sm), definition)
        directory = str(project_directory(sm))
        run_id = sm.init_run(definition.name, {}, working_directory=directory)
        fail_at(sm, run_id, WORK_STEP)

        assert _shown(run_id, _options(sm, sm.load(run_id))) == PLAIN

    def test_halted_while_answering_still_owes_the_answer(self, sm: StateManager) -> None:
        run_id, _ = paused_run(sm, CheckpointKind.AGENT_QUESTION)
        failed = {"status": ExecutionStatus.FAILED.value, "halt_message": "git is broken"}

        options = _options(sm, sm.load(run_id).model_copy(update=failed))

        assert _shown(run_id, options) == OFFERED[CheckpointKind.AGENT_QUESTION]


class TestCompletedBatch:
    def _options(self, sm: StateManager, project: Path, run_id: str) -> list[ResumeOption] | None:
        cache = DefinitionCache(definition_loader(project))
        state = sm.load(run_id)
        resume, _ = resolve_resume(state, sm.runs_dir, cache, BatchReport.load, None)
        return resume_options(state, resume)

    def test_open_items_can_be_retried(self, sm: StateManager, tmp_path: Path) -> None:
        write_batch_pipeline(tmp_path, "batch")
        run_id = completed_batch_run(sm, "batch")

        expected = [(RETRY, "Retry the flagged and unfinished items")]
        assert _shown(run_id, self._options(sm, tmp_path, run_id)) == expected

    def test_nothing_open_or_two_each_steps_is_nothing_to_continue(
        self, sm: StateManager, tmp_path: Path
    ) -> None:
        write_batch_pipeline(tmp_path, "batch")
        write_batch_pipeline(tmp_path, "double", ("slices", SECOND_EACH_STEP))
        passed = completed_batch_run(sm, "batch", [BatchItemRecord("1", "a", ItemOutcome.PASSED)])
        double = completed_batch_run(sm, "double")

        assert self._options(sm, tmp_path, passed) is None
        assert self._options(sm, tmp_path, double) is None
