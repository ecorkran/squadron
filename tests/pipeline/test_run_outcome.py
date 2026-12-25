"""``sq runs wait --json`` outcome document (#244, Amoeba S10)."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from typer.testing import CliRunner

import squadron.pipeline.steps.loop  # noqa: F401 — trigger LoopStepType registration
from squadron.cli.app import app
from squadron.pipeline.convergence import ComparedReview, NotConvergingPause
from squadron.pipeline.executor import ExecutionStatus, StepResult, execute_pipeline
from squadron.pipeline.failure_kind import FAILURE_KIND_KEY, FailureKind
from squadron.pipeline.models import ActionResult, PipelineDefinition, StepConfig
from squadron.pipeline.parent_conflict import ParentConflictPause
from squadron.pipeline.pause_kind import CheckpointKind, checkpoint_kind
from squadron.pipeline.run_outcome import run_outcome, usage_limit_resets_at
from squadron.pipeline.run_wait import WaitOutcome
from squadron.pipeline.state import StateManager
from squadron.pipeline.steps import register_step_type

runner = CliRunner()


def _register(name: str, action_type: str) -> None:
    step_type = MagicMock()
    step_type.expand.return_value = [(action_type, {})]
    register_step_type(name, step_type)


def _review(verdict: str) -> ActionResult:
    return ActionResult(
        success=True,
        action_type="review",
        outputs={"review_file": "project-documents/user/reviews/105-review.code.stub.md"},
        verdict=verdict,
        metadata={"template": "code"},
    )


def _action(results: list[ActionResult]) -> MagicMock:
    action = MagicMock()
    action.execute = AsyncMock(side_effect=results)
    return action


def _loop_definition() -> PipelineDefinition:
    _register("_ro_review", "review")
    loop = StepConfig(
        step_type="loop",
        name="revise-code",
        config={
            "max": "{max-revisions}",
            "until": "review.pass",
            "on_exhaust": "checkpoint",
            "steps": [{"_ro_review": {}}],
        },
    )
    return PipelineDefinition(
        name="outcome", description="t", params={"max-revisions": "2"}, steps=[loop]
    )


def _single(name: str, action_type: str) -> PipelineDefinition:
    _register(f"_ro_{name}", action_type)
    step = StepConfig(step_type=f"_ro_{name}", name=name, config={})
    return PipelineDefinition(name="outcome", description="t", params={}, steps=[step])


async def _run(
    tmp_path: Path, definition: PipelineDefinition, registry: dict[str, object]
) -> tuple[StateManager, str]:
    sm = StateManager(runs_dir=tmp_path / "runs")
    run_id = sm.init_run("outcome", {})
    result = await execute_pipeline(
        definition,
        {},
        resolver=MagicMock(),
        cf_client=MagicMock(),
        run_id=run_id,
        observer=sm.observer(run_id),
        _action_registry=registry,
    )
    sm.finalize(run_id, result)
    return sm, run_id


@pytest.mark.asyncio
async def test_exhausted_loop_reports_kind_round_limit_and_review_file(tmp_path: Path) -> None:
    definition = _loop_definition()
    sm, run_id = await _run(tmp_path, definition, {"review": _action([_review("FAIL")] * 2)})

    doc = run_outcome(run_id, WaitOutcome.PAUSED, sm.load(run_id), lambda _: definition)

    assert doc["outcome"] == "paused" and doc["status"] == "paused"
    assert doc["failure"] is None
    checkpoint = doc["checkpoint"]
    assert isinstance(checkpoint, dict)
    assert checkpoint["kind"] == "loop_exhausted"
    assert (checkpoint["step"], checkpoint["is_loop"]) == ("revise-code", True)
    assert (checkpoint["round"], checkpoint["max_rounds"]) == (2, 2)
    assert checkpoint["verdict"] == "FAIL"
    assert checkpoint["review_file"] == "project-documents/user/reviews/105-review.code.stub.md"
    assert checkpoint["paused_at"] is not None


@pytest.mark.asyncio
async def test_an_unloadable_pipeline_leaves_max_rounds_unknown(tmp_path: Path) -> None:
    definition = _loop_definition()
    sm, run_id = await _run(tmp_path, definition, {"review": _action([_review("FAIL")] * 2)})

    def missing(_: str) -> PipelineDefinition:
        raise FileNotFoundError("gone")

    checkpoint = run_outcome(run_id, WaitOutcome.PAUSED, sm.load(run_id), missing)["checkpoint"]

    assert isinstance(checkpoint, dict) and checkpoint["max_rounds"] is None


@pytest.mark.asyncio
async def test_a_hand_off_pause_is_awaits_human(tmp_path: Path) -> None:
    blocked = ActionResult(
        success=False, action_type="work", outputs={}, error="BLOCKED: needs a key", awaits_human=True
    )
    sm, run_id = await _run(tmp_path, _single("implement", "work"), {"work": _action([blocked])})

    checkpoint = run_outcome(run_id, WaitOutcome.PAUSED, sm.load(run_id))["checkpoint"]

    assert isinstance(checkpoint, dict)
    assert (checkpoint["kind"], checkpoint["is_loop"], checkpoint["round"]) == (
        "awaits_human",
        False,
        None,
    )


@pytest.mark.asyncio
async def test_a_failed_run_reports_kind_step_and_message(tmp_path: Path) -> None:
    capped = ActionResult(
        success=False,
        action_type="work",
        outputs={},
        error="cost cap crossed",
        metadata={FAILURE_KIND_KEY: FailureKind.COST_CAP.value},
    )
    sm, run_id = await _run(tmp_path, _single("implement", "work"), {"work": _action([capped])})

    doc = run_outcome(run_id, WaitOutcome.FAILED, sm.load(run_id))

    assert doc["status"] == ExecutionStatus.FAILED.value and doc["checkpoint"] is None
    assert doc["failure"] == {
        "kind": "cost_cap",
        "step": "implement",
        "message": "cost cap crossed",
        "agent_text": None,
    }


@pytest.mark.asyncio
async def test_a_failed_artifact_check_reports_the_agents_text(tmp_path: Path) -> None:
    """failure.agent_text is the agent's final text, separate from the message."""
    from squadron.pipeline.failure_kind import AGENT_TEXT_KEY

    missing = ActionResult(
        success=False,
        action_type="work",
        outputs={},
        error='no artifact; agent\'s final text: "I gave up."',
        metadata={FAILURE_KIND_KEY: FailureKind.ARTIFACT_MISSING.value, AGENT_TEXT_KEY: "I gave up."},
    )
    sm, run_id = await _run(tmp_path, _single("design", "work"), {"work": _action([missing])})

    doc = run_outcome(run_id, WaitOutcome.FAILED, sm.load(run_id))

    assert doc["failure"] == {
        "kind": "artifact_missing",
        "step": "design",
        "message": 'no artifact; agent\'s final text: "I gave up."',
        "agent_text": "I gave up.",
    }


def test_an_unreadable_run_carries_only_its_id_and_outcome() -> None:
    assert run_outcome("run-x", WaitOutcome.NOT_FOUND, None) == {
        "run_id": "run-x",
        "outcome": "not_found",
    }


def test_cli_json_with_zero_timeout_on_a_running_run(tmp_path: Path) -> None:
    sm = StateManager(runs_dir=tmp_path / "runs")
    run_id = sm.init_run("outcome", {})

    with patch("squadron.cli.commands.runs.StateManager", return_value=sm):
        result = runner.invoke(app, ["runs", "wait", run_id, "--timeout", "0", "--json"])

    assert result.exit_code == 4
    doc = json.loads(result.stdout)
    assert (doc["run_id"], doc["outcome"], doc["status"]) == (run_id, "timed_out", "running")
    assert doc["checkpoint"] is None and doc["failure"] is None


@pytest.mark.asyncio
async def test_a_checkpoint_prompt_that_exits_is_interactive_checkpoint(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("SQUADRON_NO_INTERACTIVE", "1")
    paused = ActionResult(
        success=True, action_type="checkpoint", outputs={"checkpoint": "paused"}, verdict="CONCERNS"
    )
    sm, run_id = await _run(
        tmp_path, _single("design", "checkpoint"), {"checkpoint": _action([paused])}
    )

    checkpoint = run_outcome(run_id, WaitOutcome.PAUSED, sm.load(run_id))["checkpoint"]

    assert isinstance(checkpoint, dict)
    assert (checkpoint["kind"], checkpoint["verdict"]) == ("interactive_checkpoint", "CONCERNS")


@pytest.mark.asyncio
async def test_a_completed_run_lists_every_review_in_order(tmp_path: Path) -> None:
    definition = _loop_definition()
    sm, run_id = await _run(
        tmp_path, definition, {"review": _action([_review("FAIL"), _review("PASS")])}
    )

    doc = run_outcome(run_id, WaitOutcome.COMPLETED, sm.load(run_id), lambda _: definition)

    assert doc["status"] == "completed"
    path = "project-documents/user/reviews/105-review.code.stub.md"
    assert doc["reviews"] == [
        {
            "path": path,
            "paths": None,
            "template": "code",
            "verdict": "FAIL",
            "step": "revise-code",
            "round": 1,
            "counts": {"fail": 0, "concern": 0, "note": 0, "pass": 0},
        },
        {
            "path": path,
            "paths": None,
            "template": "code",
            "verdict": "PASS",
            "step": "revise-code",
            "round": 2,
            "counts": {"fail": 0, "concern": 0, "note": 0, "pass": 0},
        },
    ]


@pytest.mark.asyncio
async def test_a_run_with_no_review_has_an_empty_reviews_list(tmp_path: Path) -> None:
    done = ActionResult(success=True, action_type="work", outputs={})
    sm, run_id = await _run(tmp_path, _single("implement", "work"), {"work": _action([done])})

    assert run_outcome(run_id, WaitOutcome.COMPLETED, sm.load(run_id))["reviews"] == []


@pytest.mark.asyncio
async def test_a_usage_limit_pause_reports_kind_and_reset_time(tmp_path: Path) -> None:
    """Issue 248: the step pauses, and the outcome says when the limit resets."""
    from squadron.pipeline.failure_kind import USAGE_LIMIT_RESETS_AT_KEY

    limited = ActionResult(
        success=False,
        action_type="work",
        outputs={},
        error="usage limit reached (five_hour); resets at 2026-10-21T01:50+00:00",
        metadata={
            FAILURE_KIND_KEY: FailureKind.USAGE_LIMIT.value,
            USAGE_LIMIT_RESETS_AT_KEY: 1792547400,
        },
    )
    sm, run_id = await _run(tmp_path, _single("implement", "work"), {"work": _action([limited])})

    state = sm.load(run_id)
    checkpoint = run_outcome(run_id, WaitOutcome.PAUSED, state)["checkpoint"]

    assert state.status == ExecutionStatus.PAUSED.value
    assert isinstance(checkpoint, dict)
    assert checkpoint["kind"] == "usage_limit"
    assert checkpoint["resets_at"] == "2026-10-21T01:50:00+00:00"
    assert checkpoint["reason"] == limited.error


@pytest.mark.asyncio
@pytest.mark.parametrize("kind", [FailureKind.AGENT_QUESTION, FailureKind.UNFINISHED_TASKS])
async def test_an_agent_question_pause_reports_kind_and_question(
    tmp_path: Path, kind: FailureKind
) -> None:
    """#249, #406: an agent that stopped short pauses the step and surfaces its final text."""
    from squadron.pipeline.failure_kind import AGENT_QUESTION_KEY, AGENT_REPLY_KEY

    asked = ActionResult(
        success=False,
        action_type="work",
        outputs={},
        error="agent wrote no design artifact",
        metadata={
            FAILURE_KIND_KEY: kind.value,
            AGENT_QUESTION_KEY: "Which option do you want?",
            AGENT_REPLY_KEY: "Option A or option B.\nWhich option do you want?",
        },
    )
    sm, run_id = await _run(tmp_path, _single("design", "work"), {"work": _action([asked])})

    state = sm.load(run_id)
    checkpoint = run_outcome(run_id, WaitOutcome.PAUSED, state)["checkpoint"]

    assert state.status == ExecutionStatus.PAUSED.value
    assert isinstance(checkpoint, dict)
    assert checkpoint["kind"] == "agent_question"
    assert checkpoint["question"] == "Which option do you want?"
    assert checkpoint["reply"] == "Option A or option B.\nWhich option do you want?"
    assert checkpoint["resets_at"] is None


@pytest.mark.parametrize("exhausted", [False, True])
def test_a_parent_conflict_pause_reports_its_own_question_review_and_round(
    tmp_path: Path, exhausted: bool
) -> None:
    """The record wins over action results, and over ``loop_exhausted`` (slice 438 D5)."""
    definition = _loop_definition()
    sm = StateManager(runs_dir=tmp_path / "runs")
    run_id = sm.init_run("outcome", {})
    sm.record_step_completed(
        run_id,
        StepResult(
            step_name="revise-code",
            step_type="loop",
            status=ExecutionStatus.PAUSED,
            action_results=[_review("FAIL")] if exhausted else [],
            iteration=2,
            exhausted=exhausted,
            parent_conflict=ParentConflictPause(
                question="Which wins?", review_file="paused.md", resume_round=2, verdict="FAIL"
            ),
        ),
    )

    checkpoint = run_outcome(run_id, WaitOutcome.PAUSED, sm.load(run_id), lambda _: definition)[
        "checkpoint"
    ]

    assert isinstance(checkpoint, dict)
    assert checkpoint["kind"] == "parent_conflict"
    assert (checkpoint["question"], checkpoint["review_file"]) == ("Which wins?", "paused.md")
    assert (checkpoint["round"], checkpoint["max_rounds"]) == (2, 2)
    assert checkpoint["verdict"] == "FAIL"


def test_a_pause_with_no_conflict_record_and_no_markers_is_other(tmp_path: Path) -> None:
    sm = StateManager(runs_dir=tmp_path / "runs")
    run_id = sm.init_run("outcome", {})
    sm.record_step_completed(
        run_id,
        StepResult(
            step_name="design", step_type="phase", status=ExecutionStatus.PAUSED, action_results=[]
        ),
    )

    checkpoint = run_outcome(run_id, WaitOutcome.PAUSED, sm.load(run_id))["checkpoint"]

    assert isinstance(checkpoint, dict)
    assert (checkpoint["kind"], checkpoint["question"], checkpoint["review_file"]) == (
        "other",
        None,
        None,
    )


@pytest.mark.asyncio
async def test_checkpoint_kind_of_an_exhausted_loop(tmp_path: Path) -> None:
    sm, run_id = await _run(tmp_path, _loop_definition(), {"review": _action([_review("FAIL")] * 2)})

    assert checkpoint_kind(sm.load(run_id)) is CheckpointKind.LOOP_EXHAUSTED


@pytest.mark.asyncio
async def test_checkpoint_kind_of_a_writers_question(tmp_path: Path) -> None:
    from squadron.pipeline.failure_kind import AGENT_QUESTION_KEY

    asked = ActionResult(
        success=False,
        action_type="work",
        outputs={},
        error="agent stopped on a question",
        metadata={
            FAILURE_KIND_KEY: FailureKind.AGENT_QUESTION.value,
            AGENT_QUESTION_KEY: "Which option?",
        },
    )
    sm, run_id = await _run(tmp_path, _single("implement", "work"), {"work": _action([asked])})

    assert checkpoint_kind(sm.load(run_id)) is CheckpointKind.AGENT_QUESTION


@pytest.mark.asyncio
async def test_checkpoint_kind_of_a_hand_off(tmp_path: Path) -> None:
    blocked = ActionResult(
        success=False, action_type="work", outputs={}, error="BLOCKED: x", awaits_human=True
    )
    sm, run_id = await _run(tmp_path, _single("implement", "work"), {"work": _action([blocked])})

    assert checkpoint_kind(sm.load(run_id)) is CheckpointKind.AWAITS_HUMAN


@pytest.mark.asyncio
async def test_checkpoint_kind_and_reset_time_of_a_completed_run_are_none(tmp_path: Path) -> None:
    done = ActionResult(success=True, action_type="work", outputs={})
    sm, run_id = await _run(tmp_path, _single("implement", "work"), {"work": _action([done])})
    state = sm.load(run_id)

    assert state.status == ExecutionStatus.COMPLETED.value
    assert checkpoint_kind(state) is None
    assert usage_limit_resets_at(state) is None


@pytest.mark.asyncio
async def test_usage_limit_reset_time_comes_from_the_state(tmp_path: Path) -> None:
    from squadron.pipeline.failure_kind import USAGE_LIMIT_RESETS_AT_KEY

    limited = ActionResult(
        success=False,
        action_type="work",
        outputs={},
        error="usage limit reached",
        metadata={
            FAILURE_KIND_KEY: FailureKind.USAGE_LIMIT.value,
            USAGE_LIMIT_RESETS_AT_KEY: 1792547400,
        },
    )
    sm, run_id = await _run(tmp_path, _single("implement", "work"), {"work": _action([limited])})
    state = sm.load(run_id)

    assert checkpoint_kind(state) is CheckpointKind.USAGE_LIMIT
    assert usage_limit_resets_at(state) == "2026-10-21T01:50:00+00:00"


def _stalled_step(*, exhausted: bool) -> StepResult:
    counts = {"fail": 2, "concern": 8, "note": 15, "pass": 2}
    later = {"fail": 2, "concern": 10, "note": 11, "pass": 1}
    return StepResult(
        step_name="revise-code",
        step_type="loop",
        status=ExecutionStatus.PAUSED,
        action_results=[_review("CONCERNS")] if exhausted else [],
        iteration=2,
        exhausted=exhausted,
        not_converging=NotConvergingPause(
            review_file="paused.md",
            resume_round=2,
            verdict="FAIL",
            compared_reviews=(ComparedReview("FAIL", counts), ComparedReview("FAIL", later)),
            document_path="docs/design.md",
            document_lines=450,
            max_lines=300,
        ),
    )


def _checkpoint_of(tmp_path: Path, step: StepResult) -> dict[str, object]:
    definition = _loop_definition()
    sm = StateManager(runs_dir=tmp_path / "runs")
    run_id = sm.init_run("outcome", {})
    sm.record_step_completed(run_id, step)
    doc = run_outcome(run_id, WaitOutcome.PAUSED, sm.load(run_id), lambda _: definition)
    checkpoint = doc["checkpoint"]
    assert isinstance(checkpoint, dict)
    return checkpoint  # type: ignore[return-value]


@pytest.mark.parametrize("exhausted", [False, True])
def test_a_not_converging_pause_reports_its_record(tmp_path: Path, exhausted: bool) -> None:
    checkpoint = _checkpoint_of(tmp_path, _stalled_step(exhausted=exhausted))

    assert checkpoint["kind"] == "not_converging"
    assert (checkpoint["round"], checkpoint["max_rounds"]) == (2, 2)
    assert (checkpoint["review_file"], checkpoint["verdict"]) == ("paused.md", "FAIL")
    assert checkpoint["question"] is None
    assert checkpoint["convergence"] == {
        "compared_reviews": [
            {"verdict": "FAIL", "fail": 2, "concern": 8, "note": 15, "pass": 2},
            {"verdict": "FAIL", "fail": 2, "concern": 10, "note": 11, "pass": 1},
        ],
        "document": {"path": "docs/design.md", "lines": 450},
        "max_lines": 300,
        "split_advised": True,
    }


@pytest.mark.parametrize(
    "conflict",
    [None, ParentConflictPause(question="q", review_file="r", resume_round=2, verdict="FAIL")],
)
def test_other_pauses_report_no_convergence(
    tmp_path: Path, conflict: ParentConflictPause | None
) -> None:
    step = StepResult(
        step_name="revise-code",
        step_type="loop",
        status=ExecutionStatus.PAUSED,
        action_results=[_review("FAIL")],
        iteration=2,
        exhausted=True,
        parent_conflict=conflict,
    )

    assert _checkpoint_of(tmp_path, step)["convergence"] is None


def test_an_old_state_files_exhausted_loop_is_still_loop_exhausted(tmp_path: Path) -> None:
    sm = StateManager(runs_dir=tmp_path / "runs")
    run_id = sm.init_run("outcome", {})
    step = StepResult(
        step_name="revise-code",
        step_type="loop",
        status=ExecutionStatus.PAUSED,
        action_results=[_review("FAIL")],
        iteration=2,
        exhausted=True,
    )
    sm.record_step_completed(run_id, step)
    path = tmp_path / "runs" / f"{run_id}.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    for key in ("compared_reviews", "document_path", "document_lines", "max_lines"):
        del data["checkpoint"][key]
    path.write_text(json.dumps(data), encoding="utf-8")

    assert checkpoint_kind(sm.load(run_id)) is CheckpointKind.LOOP_EXHAUSTED


def test_each_review_entry_counts_its_findings(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    counted, unknown = _review("FAIL"), _review("FAIL")
    counted.findings = [{"severity": s} for s in ("fail", "concern", "concern", "note")]
    unknown.findings = [{"severity": "blocker"}]
    sm = StateManager(runs_dir=tmp_path / "runs")
    run_id = sm.init_run("outcome", {})
    sm.record_step_completed(
        run_id,
        StepResult(
            step_name="revise-code",
            step_type="loop",
            status=ExecutionStatus.COMPLETED,
            action_results=[counted, unknown],
            iteration=1,
        ),
    )

    doc = run_outcome(run_id, WaitOutcome.COMPLETED, sm.load(run_id))

    reviews = doc["reviews"]
    assert isinstance(reviews, list)
    assert [r["counts"] for r in reviews] == [  # type: ignore[index]
        {"fail": 1, "concern": 2, "note": 1, "pass": 0},
        None,
    ]
    assert any(r.levelno == logging.WARNING for r in caplog.records)
