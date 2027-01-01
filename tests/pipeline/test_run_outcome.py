"""``sq runs wait --json`` outcome document (#244, Amoeba S10)."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from unittest.mock import patch

import pytest
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.pipeline.background_review import BackgroundReviewStore, PostState, ReviewType
from squadron.pipeline.executor import ExecutionStatus, StepResult
from squadron.pipeline.failure_kind import FAILURE_KIND_KEY, FailureKind
from squadron.pipeline.models import SKIPPED_KEY, ActionResult, PipelineDefinition
from squadron.pipeline.parent_conflict import ParentConflictPause
from squadron.pipeline.pause_kind import CheckpointKind, checkpoint_kind
from squadron.pipeline.run_document import usage_limit_resets_at
from squadron.pipeline.run_outcome import run_outcome
from squadron.pipeline.run_resume import RunDirectoryUnknownError
from squadron.pipeline.run_wait import WaitOutcome
from squadron.pipeline.state import RunState, StateManager
from tests.pipeline.pause_support import (
    action,
    begin_run,
    loop_definition,
    paused_run,
    review,
    run_pipeline,
    single,
    stalled_step,
)
from tests.pipeline.review_record_support import make_completed, make_failed, review_record, saved

runner = CliRunner()


@pytest.mark.asyncio
async def test_exhausted_loop_reports_kind_round_limit_and_review_file(tmp_path: Path) -> None:
    definition = loop_definition()
    sm, run_id = await run_pipeline(tmp_path, definition, {"review": action([review("FAIL")] * 2)})

    doc = run_outcome(
        run_id, WaitOutcome.PAUSED, sm.load(run_id), lambda _: definition, runs_dir=sm.runs_dir
    )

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
    definition = loop_definition()
    sm, run_id = await run_pipeline(tmp_path, definition, {"review": action([review("FAIL")] * 2)})

    def missing(_: RunState) -> PipelineDefinition:
        raise FileNotFoundError("gone")

    checkpoint = run_outcome(
        run_id, WaitOutcome.PAUSED, sm.load(run_id), missing, runs_dir=sm.runs_dir
    )["checkpoint"]

    assert isinstance(checkpoint, dict) and checkpoint["max_rounds"] is None


@pytest.mark.asyncio
async def test_a_hand_off_pause_is_awaits_human(tmp_path: Path) -> None:
    blocked = ActionResult(
        success=False, action_type="work", outputs={}, error="BLOCKED: needs a key", awaits_human=True
    )
    sm, run_id = await run_pipeline(tmp_path, single("implement", "work"), {"work": action([blocked])})

    checkpoint = run_outcome(run_id, WaitOutcome.PAUSED, sm.load(run_id), runs_dir=sm.runs_dir)[
        "checkpoint"
    ]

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
    sm, run_id = await run_pipeline(tmp_path, single("implement", "work"), {"work": action([capped])})

    doc = run_outcome(run_id, WaitOutcome.FAILED, sm.load(run_id), runs_dir=sm.runs_dir)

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
    sm, run_id = await run_pipeline(tmp_path, single("design", "work"), {"work": action([missing])})

    doc = run_outcome(run_id, WaitOutcome.FAILED, sm.load(run_id), runs_dir=sm.runs_dir)

    assert doc["failure"] == {
        "kind": "artifact_missing",
        "step": "design",
        "message": 'no artifact; agent\'s final text: "I gave up."',
        "agent_text": "I gave up.",
    }


def test_an_unreadable_run_carries_only_its_id_and_outcome(tmp_path: Path) -> None:
    assert run_outcome("run-x", WaitOutcome.NOT_FOUND, None, runs_dir=tmp_path) == {
        "run_id": "run-x",
        "outcome": "not_found",
    }


@pytest.mark.parametrize("log_path", ["/runs/x.log", None])
def test_the_log_path_is_shown(tmp_path: Path, log_path: str | None) -> None:
    sm = StateManager(runs_dir=tmp_path)
    run_id = sm.init_run("p", {}, log_path=log_path)

    doc = run_outcome(run_id, WaitOutcome.TIMED_OUT, sm.load(run_id), runs_dir=tmp_path)

    assert doc["log_path"] == log_path


def test_cli_json_with_zero_timeout_on_a_running_run(tmp_path: Path) -> None:
    sm = StateManager(runs_dir=tmp_path / "runs")
    run_id = begin_run(sm)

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
    sm, run_id = await run_pipeline(
        tmp_path, single("design", "checkpoint"), {"checkpoint": action([paused])}
    )

    checkpoint = run_outcome(run_id, WaitOutcome.PAUSED, sm.load(run_id), runs_dir=sm.runs_dir)[
        "checkpoint"
    ]

    assert isinstance(checkpoint, dict)
    assert (checkpoint["kind"], checkpoint["verdict"]) == ("interactive_checkpoint", "CONCERNS")


@pytest.mark.asyncio
async def test_a_completed_run_lists_every_review_in_order(tmp_path: Path) -> None:
    definition = loop_definition()
    sm, run_id = await run_pipeline(
        tmp_path, definition, {"review": action([review("FAIL"), review("PASS")])}
    )

    doc = run_outcome(
        run_id, WaitOutcome.COMPLETED, sm.load(run_id), lambda _: definition, runs_dir=sm.runs_dir
    )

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
async def test_a_skipped_review_is_not_listed(tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
    """Issue 476: a caller reading the last review of a clean merge saw no verdict."""
    skipped = ActionResult(success=True, action_type="review", outputs={SKIPPED_KEY: "no changes"})
    sm, run_id = await run_pipeline(tmp_path, single("merge", "review"), {"review": action([skipped])})

    doc = run_outcome(run_id, WaitOutcome.COMPLETED, sm.load(run_id), runs_dir=sm.runs_dir)

    assert doc["reviews"] == []
    assert "no findings list" not in caplog.text


@pytest.mark.asyncio
async def test_a_run_with_no_review_has_an_empty_reviews_list(tmp_path: Path) -> None:
    done = ActionResult(success=True, action_type="work", outputs={})
    sm, run_id = await run_pipeline(tmp_path, single("implement", "work"), {"work": action([done])})

    assert (
        run_outcome(run_id, WaitOutcome.COMPLETED, sm.load(run_id), runs_dir=sm.runs_dir)["reviews"]
        == []
    )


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
    sm, run_id = await run_pipeline(tmp_path, single("implement", "work"), {"work": action([limited])})

    state = sm.load(run_id)
    checkpoint = run_outcome(run_id, WaitOutcome.PAUSED, state, runs_dir=sm.runs_dir)["checkpoint"]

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
    sm, run_id = await run_pipeline(tmp_path, single("design", "work"), {"work": action([asked])})

    state = sm.load(run_id)
    checkpoint = run_outcome(run_id, WaitOutcome.PAUSED, state, runs_dir=sm.runs_dir)["checkpoint"]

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
    definition = loop_definition()
    sm = StateManager(runs_dir=tmp_path / "runs")
    run_id = begin_run(sm)
    sm.record_step_completed(
        run_id,
        StepResult(
            step_name="revise-code",
            step_type="loop",
            status=ExecutionStatus.PAUSED,
            action_results=[review("FAIL")] if exhausted else [],
            iteration=2,
            exhausted=exhausted,
            parent_conflict=ParentConflictPause(
                question="Which wins?", review_file="paused.md", resume_round=2, verdict="FAIL"
            ),
        ),
    )

    checkpoint = run_outcome(
        run_id, WaitOutcome.PAUSED, sm.load(run_id), lambda _: definition, runs_dir=sm.runs_dir
    )["checkpoint"]

    assert isinstance(checkpoint, dict)
    assert checkpoint["kind"] == "parent_conflict"
    assert (checkpoint["question"], checkpoint["review_file"]) == ("Which wins?", "paused.md")
    assert (checkpoint["round"], checkpoint["max_rounds"]) == (2, 2)
    assert checkpoint["verdict"] == "FAIL"


def test_a_pause_with_no_conflict_record_and_no_markers_is_other(tmp_path: Path) -> None:
    sm = StateManager(runs_dir=tmp_path / "runs")
    run_id = begin_run(sm)
    sm.record_step_completed(
        run_id,
        StepResult(
            step_name="design", step_type="phase", status=ExecutionStatus.PAUSED, action_results=[]
        ),
    )

    checkpoint = run_outcome(run_id, WaitOutcome.PAUSED, sm.load(run_id), runs_dir=sm.runs_dir)[
        "checkpoint"
    ]

    assert isinstance(checkpoint, dict)
    assert (checkpoint["kind"], checkpoint["question"], checkpoint["review_file"]) == (
        "other",
        None,
        None,
    )


@pytest.mark.asyncio
async def test_checkpoint_kind_of_an_exhausted_loop(tmp_path: Path) -> None:
    sm, run_id = await run_pipeline(
        tmp_path, loop_definition(), {"review": action([review("FAIL")] * 2)}
    )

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
    sm, run_id = await run_pipeline(tmp_path, single("implement", "work"), {"work": action([asked])})

    assert checkpoint_kind(sm.load(run_id)) is CheckpointKind.AGENT_QUESTION


@pytest.mark.asyncio
async def test_checkpoint_kind_of_a_hand_off(tmp_path: Path) -> None:
    blocked = ActionResult(
        success=False, action_type="work", outputs={}, error="BLOCKED: x", awaits_human=True
    )
    sm, run_id = await run_pipeline(tmp_path, single("implement", "work"), {"work": action([blocked])})

    assert checkpoint_kind(sm.load(run_id)) is CheckpointKind.AWAITS_HUMAN


@pytest.mark.asyncio
async def test_checkpoint_kind_and_reset_time_of_a_completed_run_are_none(tmp_path: Path) -> None:
    done = ActionResult(success=True, action_type="work", outputs={})
    sm, run_id = await run_pipeline(tmp_path, single("implement", "work"), {"work": action([done])})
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
    sm, run_id = await run_pipeline(tmp_path, single("implement", "work"), {"work": action([limited])})
    state = sm.load(run_id)

    assert checkpoint_kind(state) is CheckpointKind.USAGE_LIMIT
    assert usage_limit_resets_at(state) == "2026-10-21T01:50:00+00:00"


def _checkpoint_of(tmp_path: Path, step: StepResult) -> dict[str, object]:
    definition = loop_definition()
    sm = StateManager(runs_dir=tmp_path / "runs")
    run_id = begin_run(sm)
    sm.record_step_completed(run_id, step)
    doc = run_outcome(
        run_id, WaitOutcome.PAUSED, sm.load(run_id), lambda _: definition, runs_dir=sm.runs_dir
    )
    checkpoint = doc["checkpoint"]
    assert isinstance(checkpoint, dict)
    return checkpoint  # type: ignore[return-value]


@pytest.mark.parametrize("exhausted", [False, True])
def test_a_not_converging_pause_reports_its_record(tmp_path: Path, exhausted: bool) -> None:
    checkpoint = _checkpoint_of(tmp_path, stalled_step(exhausted=exhausted))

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
        action_results=[review("FAIL")],
        iteration=2,
        exhausted=True,
        parent_conflict=conflict,
    )

    assert _checkpoint_of(tmp_path, step)["convergence"] is None


def test_an_old_state_files_exhausted_loop_is_still_loop_exhausted(tmp_path: Path) -> None:
    sm = StateManager(runs_dir=tmp_path / "runs")
    run_id = begin_run(sm)
    step = StepResult(
        step_name="revise-code",
        step_type="loop",
        status=ExecutionStatus.PAUSED,
        action_results=[review("FAIL")],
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
    counted, unknown = review("FAIL"), review("FAIL")
    counted.findings = [{"severity": s} for s in ("fail", "concern", "concern", "note")]
    unknown.findings = [{"severity": "blocker"}]
    sm = StateManager(runs_dir=tmp_path / "runs")
    run_id = begin_run(sm)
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

    doc = run_outcome(run_id, WaitOutcome.COMPLETED, sm.load(run_id), runs_dir=sm.runs_dir)

    reviews = doc["reviews"]
    assert isinstance(reviews, list)
    assert [r["counts"] for r in reviews] == [  # type: ignore[index]
        {"fail": 1, "concern": 2, "note": 1, "pass": 0},
        None,
    ]
    assert any(r.levelno == logging.WARNING for r in caplog.records)


def _without_directory(state: RunState) -> RunState:
    return state.model_copy(update={"working_directory": None})


def test_a_run_without_a_directory_is_refused_until_one_is_given(tmp_path: Path) -> None:
    sm = StateManager(runs_dir=tmp_path / "runs")
    run_id, _ = paused_run(sm, CheckpointKind.LOOP_EXHAUSTED)
    recorded = sm.load(run_id)
    state = _without_directory(recorded)
    assert recorded.working_directory is not None

    with pytest.raises(RunDirectoryUnknownError, match=run_id):
        run_outcome(run_id, WaitOutcome.PAUSED, state, runs_dir=sm.runs_dir)
    given = Path(recorded.working_directory)
    checkpoint = run_outcome(
        run_id, WaitOutcome.PAUSED, state, unrecorded_directory=given, runs_dir=sm.runs_dir
    )["checkpoint"]

    assert isinstance(checkpoint, dict) and checkpoint["max_rounds"] == 2


@pytest.mark.parametrize("flag", [True, False, None])
def test_the_checkpoint_says_whether_the_pause_is_left_to_a_command(
    tmp_path: Path, flag: bool | None
) -> None:
    sm = StateManager(runs_dir=tmp_path / "runs")
    run_id, _ = paused_run(sm, CheckpointKind.OTHER)
    state = sm.load(run_id)
    assert state.checkpoint is not None
    state.checkpoint.has_pause_command = flag  # None: a record from before the flag

    checkpoint = run_outcome(run_id, WaitOutcome.PAUSED, state, runs_dir=sm.runs_dir)["checkpoint"]

    assert isinstance(checkpoint, dict) and checkpoint["has_pause_command"] is flag


class TestReviewOutcome:
    """The document of a background review (484 D7)."""

    @pytest.fixture
    def store(self, tmp_path: Path) -> BackgroundReviewStore:
        return BackgroundReviewStore(tmp_path / "background-reviews")

    def _document(
        self, store: BackgroundReviewStore, run_id: str, outcome: WaitOutcome
    ) -> dict[str, object]:
        return run_outcome(run_id, outcome, store.load(run_id), runs_dir=store.records_dir)

    def test_a_completed_review_has_the_values_of_the_design(
        self, store: BackgroundReviewStore
    ) -> None:
        record = review_record(store, ReviewType.PR, "github.com/o/r#7", post=PostState.POSTED)
        run_id = make_completed(
            store, record, saved("/r/a.md", "FAIL", fail=1), saved("/r/b.md", "PASS", note=2)
        )

        doc = self._document(store, run_id, WaitOutcome.COMPLETED)

        kept = store.load(run_id)
        assert doc == {
            "run_id": run_id,
            "outcome": "completed",
            "kind": "review",
            "review": {
                "type": "pr",
                "target": "github.com/o/r#7",
                "model": "opus",
                "post": "posted",
            },
            "status": "completed",
            "pipeline": None,
            "started_at": kept.started_at.isoformat(),
            "updated_at": kept.updated_at.isoformat(),
            "liveness": None,
            "log_path": kept.log_path,
            "checkpoint": None,
            "failure": None,
            "resume_options": None,
            "unfinished_pause": None,
            "reviews": [
                {
                    "path": path,
                    "paths": None,
                    "template": "code",
                    "verdict": verdict,
                    "step": None,
                    "round": None,
                    "counts": {"fail": 0, "concern": 0, "note": 0, "pass": 0} | counts,
                }
                for path, verdict, counts in (
                    ("/r/a.md", "FAIL", {"fail": 1}),
                    ("/r/b.md", "PASS", {"note": 2}),
                )
            ],
            "checks": None,
            "untrusted_text": ["failure.message"],
        }

    def test_a_failed_review_reports_its_kind_and_message(self, store: BackgroundReviewStore) -> None:
        run_id = make_failed(store, kind="provider_error", message="overloaded")

        doc = self._document(store, run_id, WaitOutcome.FAILED)

        assert doc["failure"] == {
            "kind": "provider_error",
            "step": None,
            "message": "overloaded",
            "agent_text": None,
        }
        assert doc["review"] == {"type": "slice", "target": "484", "model": "opus", "post": None}

    @pytest.mark.asyncio
    async def test_it_has_exactly_the_keys_of_a_run(
        self, store: BackgroundReviewStore, tmp_path: Path
    ) -> None:
        definition = loop_definition()
        sm, run_id = await run_pipeline(tmp_path, definition, {"review": action([review("FAIL")] * 2)})
        of_a_run = run_outcome(
            run_id, WaitOutcome.PAUSED, sm.load(run_id), lambda _: definition, runs_dir=sm.runs_dir
        )

        of_a_review = self._document(store, make_completed(store), WaitOutcome.COMPLETED)

        assert list(of_a_review) == list(of_a_run)
        run_entries, review_entries = of_a_run["reviews"], of_a_review["reviews"]
        assert isinstance(run_entries, list) and isinstance(review_entries, list)
        assert set(review_entries[0]) == set(run_entries[0])
        assert (of_a_run["kind"], of_a_run["review"]) == ("run", None)
