"""How to continue a run, in the outcome document (slice 481 D1, D2, D4, D5)."""

from __future__ import annotations

import json
import logging
import shutil
from pathlib import Path

import pytest

from squadron.pipeline.batch_report import BatchReport
from squadron.pipeline.control_params import RUN_UNTIL
from squadron.pipeline.executor import ExecutionStatus
from squadron.pipeline.loader import project_pipelines_dir
from squadron.pipeline.owned_record import RUNNING_STATUS
from squadron.pipeline.pause_kind import CheckpointKind
from squadron.pipeline.resume_options import resume_options
from squadron.pipeline.run_liveness import RunLiveness
from squadron.pipeline.run_outcome import UNTRUSTED_TEXT, run_outcome
from squadron.pipeline.run_resume import DefinitionCache, resolve_resume, run_definition_loader
from squadron.pipeline.run_wait import WaitOutcome
from squadron.pipeline.state import RunState, StateManager
from tests.pipeline.pause_support import (
    BLOCKED,
    CONFLICT_QUESTION,
    QUESTION,
    REPLY,
    WORK_STEP,
    action,
    capped_result,
    executed_run,
    paused_run,
    project_directory,
    single,
    with_later_step,
    write_definition,
)
from tests.pipeline.run_listing_support import STEP_NAMES, fail_at, write_step_pipeline

_OUTCOME_LOGGER = "squadron.pipeline.run_outcome"


@pytest.fixture
def sm(tmp_path: Path) -> StateManager:
    return StateManager(runs_dir=tmp_path / "runs")


def _document(
    sm: StateManager, state: RunState, liveness: RunLiveness | None = None
) -> dict[str, object]:
    outcomes = {
        ExecutionStatus.PAUSED.value: WaitOutcome.PAUSED,
        ExecutionStatus.FAILED.value: WaitOutcome.FAILED,
        RUNNING_STATUS: WaitOutcome.ORPHANED,
    }
    outcome = outcomes[state.status]
    return run_outcome(state.run_id, outcome, state, runs_dir=sm.runs_dir, liveness=liveness)


def _object(document: dict[str, object], key: str) -> dict[str, object]:
    value = document[key]
    assert isinstance(value, dict)
    return value  # type: ignore[return-value]


def _orphaned(state: RunState) -> RunState:
    return state.model_copy(update={"status": RUNNING_STATUS})


def _causes(caplog: pytest.LogCaptureFixture) -> list[str]:
    return [
        r.getMessage()
        for r in caplog.records
        if r.name == _OUTCOME_LOGGER and r.levelno == logging.WARNING
    ]


@pytest.mark.parametrize("kind", list(CheckpointKind))
def test_the_document_has_the_options_of_the_pause(sm: StateManager, kind: CheckpointKind) -> None:
    run_id, _ = paused_run(sm, kind)
    state = sm.load(run_id)
    cache = DefinitionCache(run_definition_loader(None))
    resume, _ = resolve_resume(state, sm.runs_dir, cache, BatchReport.load, None)
    expected = resume_options(state, resume)

    document = _document(sm, state)

    assert expected
    assert document["kind"] == "run"
    assert document["resume_options"] == [option.document() for option in expected]
    assert document["unfinished_pause"] is None
    commands = json.dumps([option.command for option in expected])
    for text in (QUESTION, REPLY, CONFLICT_QUESTION, BLOCKED):
        assert text not in commands


def test_a_blocked_run_says_what_it_needs(sm: StateManager) -> None:
    run_id, _ = paused_run(sm, CheckpointKind.AWAITS_HUMAN)
    checkpoint = _object(_document(sm, sm.load(run_id)), "checkpoint")

    assert (checkpoint["message"], checkpoint["reason"]) == (BLOCKED, "checkpoint")


def test_a_pause_with_no_failed_action_has_no_message(sm: StateManager) -> None:
    run_id, _ = paused_run(sm, CheckpointKind.PARENT_CONFLICT)

    assert _object(_document(sm, sm.load(run_id)), "checkpoint")["message"] is None


def test_a_run_that_died_answering_shows_what_it_was_asked(sm: StateManager) -> None:
    run_id, _ = paused_run(sm, CheckpointKind.AGENT_QUESTION)
    paused = sm.load(run_id)

    document = _document(sm, _orphaned(paused), RunLiveness.ORPHANED)

    assert document["checkpoint"] is None
    pause = _object(document, "unfinished_pause")
    assert (pause["question"], pause["reply"]) == (QUESTION, REPLY)
    assert pause == _document(sm, paused)["checkpoint"]


def test_a_run_that_died_in_a_later_step_owes_no_answer(sm: StateManager) -> None:
    run_id, definition = paused_run(sm, CheckpointKind.AGENT_QUESTION)
    write_definition(project_directory(sm), with_later_step(definition, "later"))
    state = _orphaned(sm.load(run_id))
    done = {"status": ExecutionStatus.COMPLETED.value}
    state.completed_steps.append(state.completed_steps[-1].model_copy(update=done))

    document = _document(sm, state, RunLiveness.ORPHANED)

    assert document["unfinished_pause"] is None
    assert document["resume_options"]


class TestNothingCanBeOffered:
    """``resume_options`` is null, one warning says why, and the rest stays as it was."""

    def test_the_pipeline_file_was_deleted(
        self, sm: StateManager, caplog: pytest.LogCaptureFixture
    ) -> None:
        run_id, definition = paused_run(sm, CheckpointKind.LOOP_EXHAUSTED)
        before = _document(sm, sm.load(run_id))
        pipelines = project_pipelines_dir(project_directory(sm))
        (pipelines / f"{definition.name}.yaml").unlink()

        document = _document(sm, sm.load(run_id))

        unknown = {**_object(before, "checkpoint"), "max_rounds": None}
        assert document == before | {"resume_options": None, "checkpoint": unknown}
        [cause] = _causes(caplog)
        assert run_id in cause and "cannot be loaded" in cause

    def test_the_step_an_until_run_stops_at_was_removed(
        self, sm: StateManager, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        write_step_pipeline(project_pipelines_dir(tmp_path), "steps")
        params: dict[str, object] = {RUN_UNTIL: "removed"}
        run_id = sm.init_run("steps", params, working_directory=str(tmp_path))
        fail_at(sm, run_id, STEP_NAMES[0])

        document = _document(sm, sm.load(run_id))

        assert document["resume_options"] is None
        assert _object(document, "failure")["step"] == STEP_NAMES[0]
        [cause] = _causes(caplog)
        assert run_id in cause and "no longer has the steps" in cause

    def test_the_runs_directory_was_removed(
        self, sm: StateManager, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        run_id, _ = paused_run(sm, CheckpointKind.LOOP_EXHAUSTED)
        state = sm.load(run_id)
        moved = shutil.move(project_directory(sm), tmp_path / "moved")

        document = run_outcome(
            run_id,
            WaitOutcome.PAUSED,
            state,
            runs_dir=sm.runs_dir,
            unrecorded_directory=Path(moved),
        )

        assert document["resume_options"] is None
        assert _object(document, "checkpoint")["max_rounds"] == 2
        [cause] = _causes(caplog)
        assert run_id in cause and "is gone" in cause


def test_every_untrusted_path_is_a_key_a_document_can_have(sm: StateManager) -> None:
    run_id, _ = paused_run(sm, CheckpointKind.AGENT_QUESTION)
    paused = sm.load(run_id)
    failed_id, _ = executed_run(sm, single(WORK_STEP, "work"), {"work": action([capped_result()])})
    documents = {
        "checkpoint": _document(sm, paused),
        "unfinished_pause": _document(sm, _orphaned(paused), RunLiveness.ORPHANED),
        "failure": _document(sm, sm.load(failed_id)),
    }

    assert len(UNTRUSTED_TEXT) == len(set(UNTRUSTED_TEXT)) == 10
    for path in UNTRUSTED_TEXT:
        parent, key = path.split(".")
        assert documents[parent]["untrusted_text"] == list(UNTRUSTED_TEXT)
        assert key in _object(documents[parent], parent)
