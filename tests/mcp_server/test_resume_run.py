"""``resume_run`` (slice 483 D3, D5, D9), with real ``sq`` processes and a stub model."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import anyio
import pytest

from squadron.mcp_server.tool_spec import ToolErrorKind
from squadron.pipeline.executor import ExecutionStatus, PipelineResult
from squadron.pipeline.start_failure_kind import StartFailureKind
from tests.cli.background.failure_cases import RUN, record_paused
from tests.cli.background.resume_failure_cases import RESUME_CASES
from tests.cli.background.support import ALIAS, ONE_CALL, PAUSING, Scratch, wait_for_end
from tests.mcp_server.support import RecordedSq, connected_to_squadron


@pytest.fixture
def paused_loop(scratch: Scratch) -> None:
    """``RUN``, paused at its exhausted loop, with its first worker gone."""
    receipt = scratch.run_sq("run", PAUSING, "--background", "--run-id", RUN).document
    scratch.wait_for_status(RUN, "paused")
    wait_for_end(int(str(receipt["pid"])))


async def test_an_answer_continues_the_run(scratch: Scratch, recorded_sq: RecordedSq) -> None:
    record_paused(scratch)
    scratch.model.hold()
    async with connected_to_squadron() as caller:
        before = await caller.call("check_run", run_id=RUN)
        assert before["checkpoint"]["kind"] == "agent_question"
        receipt = await caller.call("resume_run", run_id=RUN, instructions="the first one")
        after = await caller.call("check_run", run_id=RUN)
    assert receipt == recorded_sq.document
    assert (receipt["started"], receipt["resumed"], receipt["run_id"]) == (True, True, RUN)
    assert receipt["working_directory"] == str(scratch.project)
    assert (after["status"], after["liveness"], after["checkpoint"]) == ("running", "live", None)


@pytest.mark.parametrize("instructions", ["--dry-run", 'it\'s "quoted",\n\nin a=b lines'])
async def test_instructions_reach_the_model_unchanged(scratch: Scratch, instructions: str) -> None:
    record_paused(scratch)
    async with connected_to_squadron() as caller:
        await caller.call("resume_run", run_id=RUN, instructions=instructions)
        await caller.call("check_run", run_id=RUN, wait_seconds=30)
    (prompt,) = scratch.model.prompts
    assert instructions in prompt


async def test_a_new_cost_cap(scratch: Scratch, recorded_sq: RecordedSq) -> None:
    record_paused(scratch)
    async with connected_to_squadron() as caller:
        await caller.call("resume_run", run_id=RUN, max_cost_usd=2)
    assert recorded_sq.arguments == ["run", "--background", f"--resume={RUN}", "--max-cost=2.0"]


@pytest.mark.usefixtures("paused_loop")
async def test_an_accepted_loop(scratch: Scratch) -> None:
    async with connected_to_squadron() as caller:
        receipt = await caller.call("resume_run", run_id=RUN, decision="accept")
        run = await caller.call("check_run", run_id=RUN, wait_seconds=30)
    assert receipt["resumed"] is True
    assert run["outcome"] == "completed"
    assert scratch.model.requests == 1  # accepting asks the model nothing


@pytest.mark.parametrize(
    ("arguments", "named"),
    [
        ({"decision": "retry"}, "decision"),
        ({"instructions": ""}, "instructions"),
        ({"instructions": " \n"}, "instructions"),
        ({"max_cost_usd": -1}, "max_cost_usd"),
        ({"run_id": "../x"}, "run_id"),
        ({"directory": "/"}, "directory"),
    ],
)
async def test_arguments_that_do_not_fit(
    scratch: Scratch, recorded_sq: RecordedSq, arguments: dict[str, Any], named: str
) -> None:
    record_paused(scratch)
    async with connected_to_squadron() as caller:
        kind, message = await caller.failure("resume_run", **{"run_id": RUN, **arguments})
    assert kind == ToolErrorKind.INVALID_ARGUMENTS
    assert named in message
    assert not recorded_sq.started


@pytest.mark.parametrize("case", ["no record", "another schema", "no directory", "directory is gone"])
def test_a_run_that_its_record_cannot_resume(
    scratch: Scratch, recorded_sq: RecordedSq, monkeypatch: pytest.MonkeyPatch, case: str
) -> None:
    expected = RESUME_CASES[case]
    expected.arrange(scratch, monkeypatch)
    kind, message = _failure_of_a_resume()
    assert kind == expected.kind
    assert expected.message in message
    assert not recorded_sq.started


def test_a_run_that_needs_a_terminal(
    scratch: Scratch, recorded_sq: RecordedSq, monkeypatch: pytest.MonkeyPatch
) -> None:
    expected = RESUME_CASES["at a checkpoint"]
    expected.arrange(scratch, monkeypatch)
    kind, message = _failure_of_a_resume()
    assert kind == StartFailureKind.NEEDS_TERMINAL
    assert expected.message in message
    assert recorded_sq.document["failure"]["kind"] == kind


def test_a_key_that_only_the_project_has(scratch: Scratch) -> None:
    # In capitals the host is not taken for localhost, which would need no key.
    url = scratch.model.url.replace("127.0.0.1", "LOCALHOST")
    (Path.home() / ".config" / "squadron" / "providers.toml").write_text(
        f'[profiles.{ALIAS}]\nprovider = "openai"\nbase_url = "{url}"\napi_key_env = "SCRATCH_KEY"\n'
    )
    manager = scratch.manager
    manager.init_run(ONE_CALL, {}, RUN, working_directory=str(scratch.project))
    manager.finalize(RUN, PipelineResult(ONE_CALL, ExecutionStatus.FAILED, []))
    assert _failure_of_a_resume()[0] == StartFailureKind.MISSING_CREDENTIAL

    (scratch.project / ".env").write_text("SCRATCH_KEY=not-a-real-key\n")
    anyio.run(_resume)
    scratch.wait_for_status(RUN, "completed")


async def _resume() -> dict[str, Any]:
    async with connected_to_squadron() as caller:
        return await caller.call("resume_run", run_id=RUN)


def _failure_of_a_resume() -> tuple[str, str]:
    async def resume() -> tuple[str, str]:
        async with connected_to_squadron() as caller:
            return await caller.failure("resume_run", run_id=RUN)

    return anyio.run(resume)
