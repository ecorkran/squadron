"""What the end of a run prints about continuing it (slice 481 D3)."""

from __future__ import annotations

import re
from dataclasses import replace
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock, patch

import pytest
import typer
from click.testing import Result
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.cli.commands.run import _finish_run
from squadron.cli.run_recovery import print_recovery
from squadron.config.keys import DOCUMENT_MAX_LINES_KEY
from squadron.pipeline.batch_report import BatchItemRecord, ItemOutcome
from squadron.pipeline.convergence import ComparedReview, NotConvergingPause
from squadron.pipeline.executor import ExecutionStatus, PipelineResult, StepResult
from squadron.pipeline.loader import project_pipelines_dir
from squadron.pipeline.parent_conflict import ParentConflictPause
from squadron.pipeline.pause_kind import CheckpointKind
from squadron.pipeline.run_outcome import run_outcome
from squadron.pipeline.run_wait import WaitOutcome
from squadron.pipeline.state import StateManager
from tests.pipeline.pause_support import (
    LOOP_STEP,
    PIPELINE,
    QUESTION,
    WORK_STEP,
    action,
    asked_result,
    executed_run,
    loop_definition,
    paused_run,
    project_directory,
    record_pause,
    single,
    write_definition,
)
from tests.pipeline.run_listing_support import (
    SECOND_EACH_STEP,
    completed_batch_run,
    fail_at,
    warned,
    write_batch_pipeline,
)

_RUN = "squadron.cli.commands.run"
_OPTION = re.compile(r"^(?P<description>[^:]+): (?P<command>sq run --resume .+)$")


@pytest.fixture
def sm(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> StateManager:
    """The state manager ``sq run`` makes itself (HOME is a per-test directory)."""
    shell = tmp_path / "shell"
    shell.mkdir()
    monkeypatch.chdir(shell)
    return StateManager()


def _printed(sm: StateManager, run_id: str, capsys: pytest.CaptureFixture[str]) -> tuple[str, str]:
    """The text printed for the saved run on stdout and stderr."""
    capsys.readouterr()
    print_recovery(sm.load(run_id), sm.runs_dir, Path.cwd())
    captured = capsys.readouterr()
    return captured.out, captured.err


def _finished(sm: StateManager, run_id: str, status: ExecutionStatus | None = None) -> int:
    """End ``sq run`` for the saved run, and return the exit code."""
    ended = status or ExecutionStatus(sm.load(run_id).status)
    with pytest.raises(typer.Exit) as exit_info:
        _finish_run(PipelineResult(PIPELINE, ended, [], run_id=run_id), pause_hook=False)
    return exit_info.value.exit_code


def _options(text: str) -> list[tuple[str, str]]:
    found = [_OPTION.match(line) for line in text.splitlines()]
    return [(m["description"], m["command"]) for m in found if m is not None]


def _offered(sm: StateManager, run_id: str) -> list[tuple[str, str]]:
    """The options of ``sq runs wait --json`` for the same run."""
    document = run_outcome(run_id, WaitOutcome.PAUSED, sm.load(run_id), runs_dir=sm.runs_dir)
    options: Any = document["resume_options"]
    assert options
    return [(option["description"], option["command"]) for option in options]


def _pause(**changes: Any) -> NotConvergingPause:
    """A not-converging pause under its limit, with *changes* applied."""
    earlier = ComparedReview("FAIL", {"fail": 2, "concern": 8, "note": 15, "pass": 2})
    later = ComparedReview("FAIL", {"fail": 2, "concern": 10, "note": 11, "pass": 1})
    pause = NotConvergingPause(
        review_file="reviews/1-review.md",
        resume_round=2,
        verdict="FAIL",
        compared_reviews=(earlier, later),
        document_path="docs/design.md",
        document_lines=250,
        max_lines=300,
    )
    return replace(pause, **changes)


def _stalled(sm: StateManager, capsys: pytest.CaptureFixture[str], pause: NotConvergingPause) -> str:
    step = StepResult(
        LOOP_STEP,
        "loop",
        ExecutionStatus.PAUSED,
        [],
        error=f"loop {LOOP_STEP} is not converging (paused before round 2)",
        not_converging=pause,
    )
    run_id, _ = record_pause(sm, loop_definition(), step)
    return _printed(sm, run_id, capsys)[0].replace(run_id, "r1")


# ---------------------------------------------------------------------------
# The terminal agrees with `sq runs wait --json`
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("kind", list(CheckpointKind))
def test_a_pause_prints_the_options_of_the_json(
    sm: StateManager, kind: CheckpointKind, capsys: pytest.CaptureFixture[str]
) -> None:
    run_id, _ = paused_run(sm, kind)

    assert _finished(sm, run_id) == 0

    assert _options(capsys.readouterr().out) == _offered(sm, run_id)


def test_a_failure_prints_the_options_of_the_json(
    sm: StateManager, capsys: pytest.CaptureFixture[str]
) -> None:
    write_definition(project_directory(sm), single(WORK_STEP, "work"))
    run_id = sm.init_run(PIPELINE, {}, working_directory=str(project_directory(sm)))
    fail_at(sm, run_id, WORK_STEP)

    assert _finished(sm, run_id) == 1

    printed = _options(capsys.readouterr().out)
    assert printed == _offered(sm, run_id) == [("Resume the run", f"sq run --resume {run_id}")]


@pytest.mark.parametrize("outcome", [ItemOutcome.FLAGGED, ItemOutcome.NOT_RUN])
def test_a_batch_with_open_items_prints_the_options_of_the_json(
    sm: StateManager, outcome: ItemOutcome, capsys: pytest.CaptureFixture[str]
) -> None:
    """Issue 248: the end of a run prints the command that picks it up again."""
    write_batch_pipeline(project_pipelines_dir(Path.cwd()), "batch")
    run_id = completed_batch_run(sm, "batch", [BatchItemRecord("1", "a", outcome)])
    state = sm.load(run_id)

    assert _finished(sm, run_id) == 0

    document = run_outcome(
        run_id,
        WaitOutcome.COMPLETED,
        state,
        runs_dir=sm.runs_dir,
        unrecorded_directory=Path.cwd(),
    )
    expected = "Retry the flagged and unfinished items"
    command = f"sq run --resume {run_id} --flagged"
    assert _options(capsys.readouterr().out) == [(expected, command)]
    options: Any = document["resume_options"]
    assert [option["command"] for option in options] == [command]


def test_a_batch_with_nothing_to_retry_prints_nothing(
    sm: StateManager, capsys: pytest.CaptureFixture[str]
) -> None:
    pipelines = project_pipelines_dir(Path.cwd())
    write_batch_pipeline(pipelines, "batch")
    write_batch_pipeline(pipelines, "double", ("slices", SECOND_EACH_STEP))
    passed = completed_batch_run(sm, "batch", [BatchItemRecord("1", "a", ItemOutcome.PASSED)])
    # `sq run` refuses to retry the items of a pipeline with two `each` steps.
    double = completed_batch_run(sm, "double")

    assert _printed(sm, passed, capsys) == ("", "")
    assert _printed(sm, double, capsys)[0] == ""


# ---------------------------------------------------------------------------
# What a pause shows above its options
# ---------------------------------------------------------------------------


def test_an_agents_question_is_shown(sm: StateManager, capsys: pytest.CaptureFixture[str]) -> None:
    """Issue 249."""
    run_id, _ = paused_run(sm, CheckpointKind.AGENT_QUESTION)

    out, _ = _printed(sm, run_id, capsys)

    assert out.splitlines() == [
        f"Agent is waiting for an answer: {QUESTION}",
        f'Answer the agent: sq run --resume {run_id} --instructions "<answer>"',
        f"Send the agent back without an answer: sq run --resume {run_id}",
    ]


def test_a_parent_conflict_shows_its_question_and_review_as_written(
    sm: StateManager, capsys: pytest.CaptureFixture[str]
) -> None:
    """Slice 438; ``[bold]`` in the question is text and not Rich markup."""
    question = "The design [D9] contradicts [bold]docs/arch.md[/bold]."
    pause = ParentConflictPause(
        question=question, review_file="reviews/1-review.md", resume_round=1, verdict="FAIL"
    )
    step = StepResult(LOOP_STEP, "loop", ExecutionStatus.PAUSED, [], parent_conflict=pause)
    run_id, _ = record_pause(sm, loop_definition(), step)

    out, _ = _printed(sm, run_id, capsys)

    assert out.splitlines()[:3] == [
        question,
        "Review: reviews/1-review.md",
        f'Give a ruling and run the round: sq run --resume {run_id} --instructions "<answer>"',
    ]


def test_a_loop_that_is_not_converging_shows_both_reviews(
    sm: StateManager, capsys: pytest.CaptureFixture[str]
) -> None:
    """Slice 952 D8."""
    out = _stalled(sm, capsys, _pause())

    assert out.splitlines() == [
        f"Loop {LOOP_STEP} is not converging (paused before round 2).",
        "  verdict  FAIL  CONCERN  NOTE  PASS",
        "  FAIL     2     8        15    2",
        "  FAIL     2     10       11    1",
        "Document: docs/design.md: 250 lines (limit 300).",
        "Review: reviews/1-review.md",
        "Run one more round anyway: sq run --resume r1",
        "Accept the document as is: sq run --resume r1 --decision accept",
    ]


def test_a_document_over_the_limit_gets_the_split_advice_and_no_command(
    sm: StateManager, capsys: pytest.CaptureFixture[str]
) -> None:
    out = _stalled(sm, capsys, _pause(document_lines=450))

    assert "450 lines (limit 300).\nReview: reviews/1-review.md\nOver the limit. Split" in out
    assert "sq run --resume" not in out


def test_an_unset_limit_is_named_and_advises_no_split(
    sm: StateManager, capsys: pytest.CaptureFixture[str]
) -> None:
    out = _stalled(sm, capsys, _pause(document_lines=450, max_lines=None))

    assert f"450 lines (no limit set: {DOCUMENT_MAX_LINES_KEY})." in out
    assert "Over the limit" not in out


@pytest.mark.parametrize(
    ("changes", "expected"),
    [
        ({"document_lines": None}, "docs/design.md: line count unavailable (limit 300)."),
        ({"document_path": None}, "Document: (no input file recorded)"),
        ({"review_file": None}, "(limit 300).\nRun one more round anyway:"),
    ],
)
def test_a_pause_with_missing_values_still_prints(
    sm: StateManager, changes: dict[str, Any], expected: str, capsys: pytest.CaptureFixture[str]
) -> None:
    assert expected in _stalled(sm, capsys, _pause(**changes))


@pytest.mark.parametrize(
    ("kind", "shown"),
    [
        (CheckpointKind.AGENT_QUESTION, QUESTION),
        (CheckpointKind.AWAITS_HUMAN, f"Step {WORK_STEP} paused earlier: BLOCKED: needs a key"),
    ],
)
def test_a_run_that_failed_while_answering_shows_the_pause_again(
    sm: StateManager, kind: CheckpointKind, shown: str, capsys: pytest.CaptureFixture[str]
) -> None:
    run_id, _ = paused_run(sm, kind)
    failed = PipelineResult(PIPELINE, ExecutionStatus.FAILED, [], run_id=run_id)
    sm.finalize(run_id, failed, halt_message="git is broken")
    paused_options = _offered(sm, run_id)

    assert _finished(sm, run_id) == 1

    out = capsys.readouterr().out
    assert shown in out
    assert _options(out) == paused_options


def test_a_long_command_stays_on_one_line(
    sm: StateManager, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("COLUMNS", raising=False)
    registry: dict[str, object] = {"work": action([asked_result()])}
    run_id, _ = executed_run(sm, single(WORK_STEP, "work"), registry)
    long_id = f"{run_id}-{'x' * 90}"
    saved = (sm.runs_dir / f"{run_id}.json").read_text()
    (sm.runs_dir / f"{long_id}.json").write_text(saved.replace(run_id, long_id))

    out, _ = _printed(sm, long_id, capsys)

    assert f'Answer the agent: sq run --resume {long_id} --instructions "<answer>"' in out.splitlines()


# ---------------------------------------------------------------------------
# When the ways to continue cannot be told
# ---------------------------------------------------------------------------


def test_a_paused_run_whose_pipeline_is_gone_is_an_error_and_no_command(
    sm: StateManager, capsys: pytest.CaptureFixture[str]
) -> None:
    run_id, _ = paused_run(sm, CheckpointKind.LOOP_EXHAUSTED)
    (project_pipelines_dir(project_directory(sm)) / f"{PIPELINE}.yaml").unlink()

    assert _finished(sm, run_id) == 0

    captured = capsys.readouterr()
    assert "sq run --resume" not in captured.out + captured.err
    assert f"cannot tell how to continue run {run_id} <pipeline unavailable>" in captured.err


def test_a_completed_batch_whose_pipeline_is_gone_warns_and_prints_no_error(
    sm: StateManager, capsys: pytest.CaptureFixture[str], caplog: pytest.LogCaptureFixture
) -> None:
    pipelines = project_pipelines_dir(Path.cwd())
    write_batch_pipeline(pipelines, "batch")
    run_id = completed_batch_run(sm, "batch", [BatchItemRecord("1", "a", ItemOutcome.FLAGGED)])
    (pipelines / "batch.yaml").unlink()

    out, err = _printed(sm, run_id, capsys)

    assert out == ""
    assert "Error:" not in err
    assert warned(caplog, "squadron.pipeline.run_outcome", run_id, "batch", "cannot be loaded")


@pytest.mark.parametrize(
    ("status", "exit_code"), [(ExecutionStatus.PAUSED, 0), (ExecutionStatus.FAILED, 1)]
)
@pytest.mark.parametrize("content", [None, "{not json"], ids=["missing", "corrupt"])
def test_an_unreadable_state_is_an_error_and_starts_no_command(
    sm: StateManager,
    status: ExecutionStatus,
    exit_code: int,
    content: str | None,
    capsys: pytest.CaptureFixture[str],
) -> None:
    run_id, _ = paused_run(sm, CheckpointKind.LOOP_EXHAUSTED)
    path = sm.runs_dir / f"{run_id}.json"
    path.unlink() if content is None else path.write_text(content)

    with patch(f"{_RUN}.start_pause_command") as start, pytest.raises(typer.Exit) as exit_info:
        _finish_run(PipelineResult(PIPELINE, status, [], run_id=run_id), pause_hook=True)

    captured = capsys.readouterr()
    assert exit_info.value.exit_code == exit_code
    assert f"cannot read run {run_id}" in captured.err
    assert "sq run --resume" not in captured.out + captured.err
    start.assert_not_called()


# ---------------------------------------------------------------------------
# A plain `sq run` at a terminal that matches a paused run
# ---------------------------------------------------------------------------


def _run_at_a_terminal(answer: str, runner: AsyncMock) -> Result:
    with (
        patch(f"{_RUN}._run_pipeline_sdk", runner),
        patch(f"{_RUN}._check_cf"),
        patch("click.testing._NamedTextIOWrapper.isatty", return_value=True, create=True),
    ):
        return CliRunner().invoke(app, ["run", PIPELINE], input=answer)


@pytest.mark.parametrize(
    ("kind", "held"),
    [
        (CheckpointKind.PARENT_CONFLICT, True),
        (CheckpointKind.NOT_CONVERGING, True),
        (CheckpointKind.AGENT_QUESTION, False),
        (CheckpointKind.LOOP_EXHAUSTED, False),
    ],
)
def test_a_matching_pause_is_shown_or_offered_for_resume(
    sm: StateManager, kind: CheckpointKind, held: bool, monkeypatch: pytest.MonkeyPatch
) -> None:
    run_id, definition = paused_run(sm, kind)
    params = dict(definition.params)
    _record_params(sm, run_id, params)
    monkeypatch.chdir(project_directory(sm))
    fresh = AsyncMock(return_value=PipelineResult(PIPELINE, ExecutionStatus.COMPLETED, []))

    result = _run_at_a_terminal("n\n", fresh)

    assert result.exit_code == 0, result.output
    assert ("Start a new run instead?" in result.output) is held
    assert (f"Found a paused run ({run_id}). Resume?" in result.output) is not held
    assert _options(result.output) == (_offered(sm, run_id) if held else [])
    assert fresh.called is not held  # declining a resume starts a new run


def _record_params(sm: StateManager, run_id: str, params: dict[str, object]) -> None:
    """Give a saved run the params ``sq run`` would have recorded, so it is matched."""
    state = sm.load(run_id)
    state.params = params
    (sm.runs_dir / f"{run_id}.json").write_text(state.model_dump_json())


def test_a_resumed_run_of_another_checkout_prints_its_own_options(
    sm: StateManager, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The pipeline ``sq run`` loaded here has the same name and other steps."""
    run_id, _ = paused_run(sm, CheckpointKind.AGENT_QUESTION)
    here = tmp_path / "here"
    write_definition(here, single("other", "work"))
    monkeypatch.chdir(here)

    async def halted(*_: object, **__: object) -> PipelineResult:
        result = PipelineResult(PIPELINE, ExecutionStatus.FAILED, [], run_id=run_id)
        sm.finalize(run_id, result, halt_message="git is broken")
        return result

    result = _run_at_a_terminal("y\n", AsyncMock(side_effect=halted))

    assert result.exit_code == 1, result.output
    printed = _options(result.output)
    assert printed == _offered(sm, run_id)
    assert printed[0][0] == "Answer the agent"
