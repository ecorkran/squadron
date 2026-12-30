"""``start_pipeline`` (slice 483 D3, D5, D9), with real ``sq`` processes and a stub model."""

from __future__ import annotations

from typing import Any

import pytest

from squadron.mcp_server.tool_spec import ToolErrorKind
from squadron.pipeline.control_params import RUN_MAX_COST
from squadron.pipeline.run_lock import project_run_lock
from squadron.pipeline.start_failure_kind import StartFailureKind
from tests.cli.background.failure_cases import RUN, record_paused
from tests.cli.background.support import LOCKING, ONE_CALL, PAUSING, WITH_WORD, Scratch
from tests.mcp_server.support import RecordedSq, connected_to_squadron, text_of
from tests.mcp_server.test_process import SQ_MCP, Wire


async def test_a_receipt_is_what_sq_printed(scratch: Scratch, recorded_sq: RecordedSq) -> None:
    async with connected_to_squadron() as caller:
        receipt = await caller.call(
            "start_pipeline", directory=str(scratch.project), pipeline=ONE_CALL, max_cost_usd=0.5
        )
    assert receipt == recorded_sq.document
    assert (receipt["started"], receipt["pipeline"]) == (True, ONE_CALL)
    assert receipt["working_directory"] == str(scratch.project)
    run = scratch.wait_for_status(receipt["run_id"], "completed")
    assert run.params[RUN_MAX_COST] == 0.5


def test_the_run_goes_on_when_the_client_is_gone(scratch: Scratch) -> None:
    scratch.model.hold()
    first = Wire(str(SQ_MCP))
    receipt = first.call("start_pipeline", directory=str(scratch.project), pipeline=ONE_CALL)
    run_id = receipt["result"]["structuredContent"]["run_id"]
    scratch.model.wait_for_request()
    first.close()
    scratch.model.release()

    second = Wire(str(SQ_MCP))
    run = second.call("check_run", run_id=run_id, wait_seconds=30)["result"]["structuredContent"]
    second.close()
    assert (run["run_id"], run["outcome"]) == (run_id, "completed")


async def test_params_reach_the_run(scratch: Scratch) -> None:
    word = "it's a \"word\" with = and 'quotes'"
    async with connected_to_squadron() as caller:
        receipt = await caller.call(
            "start_pipeline",
            directory=str(scratch.project),
            pipeline=WITH_WORD,
            target="--first",
            params={"said": word, "count": 3, "share": 0.5, "strict": True, "loose": False},
        )
    params = scratch.manager.load(receipt["run_id"]).params
    assert params["word"] == "--first"
    given = {name: params[name] for name in ("said", "count", "share", "strict", "loose")}
    assert given == {"said": word, "count": "3", "share": "0.5", "strict": "true", "loose": "false"}


@pytest.mark.parametrize(
    ("arguments", "named"),
    [
        ({"params": {"word": "a,b=2"}}, "'word'"),
        ({"params": {"a,b": "x"}}, "'a,b'"),
        ({"params": {"a=b": "x"}}, "'a=b'"),
        ({"params": {" ": "x"}}, "name"),
        ({"params": {"word": ["x"]}}, "word"),
        ({"max_cost_usd": 0}, "max_cost_usd"),
        ({"pipeline": " "}, "pipeline"),
        ({"target": ""}, "target"),
        ({"model": "opus"}, "model"),
    ],
)
async def test_arguments_that_do_not_fit(
    scratch: Scratch, recorded_sq: RecordedSq, arguments: dict[str, Any], named: str
) -> None:
    given = {"directory": str(scratch.project), "pipeline": WITH_WORD, **arguments}
    async with connected_to_squadron() as caller:
        kind, message = await caller.failure("start_pipeline", **given)
    assert kind == ToolErrorKind.INVALID_ARGUMENTS
    assert named in message
    assert not recorded_sq.started


async def test_a_pipeline_is_never_an_option(scratch: Scratch) -> None:
    async with connected_to_squadron() as caller:
        kind, message = await caller.failure(
            "start_pipeline", directory=str(scratch.project), pipeline="--dry-run"
        )
    assert kind == StartFailureKind.UNKNOWN_PIPELINE
    assert "--dry-run" in message


async def test_a_paused_run_of_the_same_work(scratch: Scratch, recorded_sq: RecordedSq) -> None:
    record_paused(scratch)
    start = {"directory": str(scratch.project), "pipeline": PAUSING}
    async with connected_to_squadron() as caller:
        refused = await caller.result("start_pipeline", **start)
        assert refused.is_error
        assert refused.structured_content == recorded_sq.document
        failure = refused.structured_content["failure"]
        assert failure["kind"] == StartFailureKind.PAUSED_RUN_EXISTS
        assert failure["paused_run"]["run_id"] == RUN
        assert failure["paused_run"]["resume_options"]

        second = await caller.call("start_pipeline", **start, start_new=True)
    assert second["run_id"] != RUN
    assert scratch.manager.load(RUN).status == "paused"
    scratch.wait_for_status(second["run_id"], "paused")


async def test_a_locked_checkout_names_its_holder(scratch: Scratch, recorded_sq: RecordedSq) -> None:
    async with connected_to_squadron() as caller:
        with project_run_lock(str(scratch.project)):
            refused = await caller.result(
                "start_pipeline", directory=str(scratch.project), pipeline=LOCKING
            )
    assert refused.is_error
    failure = refused.structured_content["failure"]
    assert failure["kind"] == StartFailureKind.CHECKOUT_LOCKED
    assert failure["holder"]
    assert refused.structured_content == recorded_sq.document
    assert text_of(refused).startswith(f"{StartFailureKind.CHECKOUT_LOCKED}: ")
