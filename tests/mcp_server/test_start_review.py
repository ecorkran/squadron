"""``start_review`` (slice 484 D9), with real ``sq`` processes and a stub model."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from squadron.mcp_server import sq_command
from squadron.mcp_server.tool_spec import ToolErrorKind
from squadron.pipeline.background_review import ReviewType
from squadron.pipeline.run_liveness import process_alive
from squadron.pipeline.start_failure_kind import StartFailureKind
from tests.cli.background.code_host import NUMBER, TARGET, Call, CodeHost, add_code_host
from tests.cli.background.review_project import (
    ARCH_FILE,
    INITIATIVE,
    PASSING,
    SLICE,
    SLICE_BRANCH,
    design_file,
    write_review_project,
)
from tests.cli.background.support import ALIAS, CfMode, Scratch
from tests.mcp_server.support import RecordedSq, connected_to_squadron, text_of
from tests.mcp_server.test_process import SQ_MCP, Wire


@pytest.fixture
def review_scratch(scratch: Scratch) -> Scratch:
    write_review_project(scratch)
    scratch.model.reply = lambda _: PASSING
    return scratch


@pytest.fixture
def code_host(review_scratch: Scratch, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> CodeHost:
    return add_code_host(review_scratch.project, tmp_path / "host", monkeypatch)


@pytest.mark.usefixtures("code_host")
@pytest.mark.parametrize(
    ("arguments", "target", "command"),
    [
        (
            {"review_type": "slice", "target": design_file(SLICE), "against": ARCH_FILE},
            design_file(SLICE),
            [f"--against={ARCH_FILE}", f"--model={ALIAS}", "--", design_file(SLICE)],
        ),
        ({"review_type": "tasks", "target": str(SLICE)}, str(SLICE), None),
        ({"review_type": "arch", "target": str(INITIATIVE)}, str(INITIATIVE), None),
        (
            {"review_type": "code", "diff": f"main...{SLICE_BRANCH}"},
            f"main...{SLICE_BRANCH}",
            [f"--diff=main...{SLICE_BRANCH}", f"--model={ALIAS}", "--"],
        ),
        ({"review_type": "pr", "target": str(NUMBER)}, TARGET, None),
    ],
    ids=list(ReviewType),
)
async def test_a_receipt_is_what_sq_printed(
    review_scratch: Scratch,
    recorded_sq: RecordedSq,
    arguments: dict[str, str],
    target: str,
    command: list[str] | None,
) -> None:
    if "against" in arguments:
        review_scratch.cf.set(CfMode.FAIL)  # or it finds the slice, and the parent, by itself
    directory = str(review_scratch.project)
    async with connected_to_squadron() as caller:
        receipt = await caller.call("start_review", directory=directory, model=ALIAS, **arguments)
    review_type = arguments["review_type"]
    after = command or [f"--model={ALIAS}", "--", arguments["target"]]
    assert recorded_sq.arguments == ["review", review_type, "--background", *after]
    assert receipt == recorded_sq.document
    assert (receipt["kind"], receipt["started"]) == ("review", True)
    assert receipt["review"] == {"type": review_type, "target": target}
    assert receipt["working_directory"] == directory
    assert review_scratch.wait_for_review(receipt).status == "completed"


def test_the_review_goes_on_when_the_client_is_gone(review_scratch: Scratch) -> None:
    review_scratch.model.hold()
    wire = Wire(str(SQ_MCP))
    answer = wire.call(
        "start_review",
        directory=str(review_scratch.project),
        review_type="slice",
        target=str(SLICE),
        model=ALIAS,
    )
    review_scratch.model.wait_for_request()
    wire.close()
    review_scratch.model.release()
    receipt = answer["result"]["structuredContent"]
    assert review_scratch.wait_for_review(receipt).status == "completed"


@pytest.mark.parametrize(
    ("arguments", "named"),
    [
        ({"review_type": "code", "post": True}, "code has no post"),
        ({"review_type": "code", "against": "x.md"}, "code has no against"),
        ({"review_type": "arch", "target": "300", "against": "x.md"}, "arch has no against"),
        ({"review_type": "slice", "target": "310", "diff": "main"}, "slice has no diff"),
        ({"review_type": "tasks", "target": "310", "inline": True}, "tasks has no inline"),
        ({"review_type": "pr", "target": "7", "diff": "a", "against": "b"}, "no against, diff"),
        ({"review_type": "slice"}, "slice needs a target"),
        ({"review_type": "tasks"}, "tasks needs a target"),
        ({"review_type": "arch"}, "arch needs a target"),
        ({"review_type": "slice", "target": " "}, "target: "),
        ({"review_type": "design", "target": "310"}, "review_type: "),
        ({"target": "310"}, "review_type: "),
        ({"review_type": "slice", "target": "310", "max": 3}, "max: "),
    ],
)
async def test_arguments_that_do_not_fit(
    scratch: Scratch, recorded_sq: RecordedSq, arguments: dict[str, Any], named: str
) -> None:
    async with connected_to_squadron() as caller:
        kind, message = await caller.failure(
            "start_review", directory=str(scratch.project), **arguments
        )
    assert kind == ToolErrorKind.INVALID_ARGUMENTS
    assert named in message
    assert not recorded_sq.started


@pytest.mark.parametrize(
    ("arguments", "expected"),
    [
        ({"review_type": "pr", "target": "7", "inline": True}, StartFailureKind.INVALID_PARAMETER),
        ({"review_type": "pr"}, StartFailureKind.MISSING_PARAMETER),
        ({"review_type": "code", "post": False}, StartFailureKind.MISSING_PARAMETER),
        ({"review_type": "slice", "target": "999"}, StartFailureKind.TARGET_NOT_FOUND),
    ],
)
async def test_sq_says_what_else_does_not_fit(
    review_scratch: Scratch,
    recorded_sq: RecordedSq,
    arguments: dict[str, Any],
    expected: StartFailureKind,
) -> None:
    async with connected_to_squadron() as caller:
        refused = await caller.result(
            "start_review", directory=str(review_scratch.project), model=ALIAS, **arguments
        )
    assert refused.is_error
    assert refused.structured_content == recorded_sq.document
    assert text_of(refused).startswith(f"{expected}: ")


async def test_a_target_is_never_an_option(
    review_scratch: Scratch, code_host: CodeHost, recorded_sq: RecordedSq
) -> None:
    async with connected_to_squadron() as caller:
        kind, _ = await caller.failure(
            "start_review",
            directory=str(review_scratch.project),
            review_type="pr",
            target="--post",
            post=False,
            model=ALIAS,
        )
    assert recorded_sq.arguments[-2:] == ["--", "--post"]
    assert kind == StartFailureKind.TARGET_NOT_FOUND
    assert code_host.writes() == []


@pytest.mark.parametrize(
    ("post", "writes"), [({}, []), ({"post": False}, []), ({"post": True}, [Call.POST])]
)
async def test_only_post_true_publishes(
    review_scratch: Scratch, code_host: CodeHost, post: dict[str, bool], writes: list[Call]
) -> None:
    async with connected_to_squadron() as caller:
        receipt = await caller.call(
            "start_review",
            directory=str(review_scratch.project),
            review_type="pr",
            target=str(NUMBER),
            model=ALIAS,
            **post,
        )
    assert review_scratch.wait_for_review(receipt).status == "completed"
    assert [written.call for written in code_host.writes()] == writes


async def test_a_review_cannot_be_resumed(review_scratch: Scratch) -> None:
    async with connected_to_squadron() as caller:
        receipt = await caller.call(
            "start_review",
            directory=str(review_scratch.project),
            review_type="slice",
            target=str(SLICE),
            model=ALIAS,
        )
        review_scratch.wait_for_review(receipt)
        kind, _ = await caller.failure("resume_run", run_id=receipt["run_id"])
    assert kind == StartFailureKind.RUN_NOT_FOUND


async def test_an_sq_that_never_returns(
    review_scratch: Scratch, recorded_sq: RecordedSq, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(sq_command, "START_LIMIT_S", 1.0)
    pid_file = recorded_sq.directory / "pid"
    script = recorded_sq.directory / "sq"
    script.write_text(f"#!/bin/sh\necho $$ > '{pid_file}'\nexec sleep 600\n")
    async with connected_to_squadron() as caller:
        kind, message = await caller.failure(
            "start_review",
            directory=str(review_scratch.project),
            review_type="slice",
            target=str(SLICE),
        )
    assert kind == ToolErrorKind.NO_ANSWER
    assert "The run or review may have started: list_runs shows it" in message
    assert process_alive(int(pid_file.read_text())) is False
