"""[hidden] Run the project's configured checks (slice 204 D9).

Used by prompt-only pipeline rendering: the harness runs this where the SDK executor would
run ``ChecksAction``. The action does the work, so the merge gate finds the same record.
"""

from __future__ import annotations

import asyncio
import os
import sys
from typing import cast

import typer

from squadron.integrations.context_forge import ContextForgeClient
from squadron.pipeline.actions.checks import (
    COMMANDS_OUTPUT,
    NO_CHECKS_TEXT,
    REUSED_OUTPUT,
    ChecksAction,
)
from squadron.pipeline.checks import CommandResult
from squadron.pipeline.models import ActionContext, ActionResult
from squadron.pipeline.resolver import ModelResolver


def checks_run() -> None:
    """[hidden] Run the configured check commands and record the result."""
    context = ActionContext(
        pipeline_name="_checks",
        run_id="",
        params={},
        step_name="_checks",
        step_index=0,
        prior_outputs={},
        resolver=ModelResolver(),
        cf_client=ContextForgeClient(),
        cwd=os.getcwd(),
    )
    result = asyncio.run(ChecksAction().execute(context))
    commands = _command_results(result)
    if not result.success:
        for command in commands:
            if not command.passed:
                print(_failure_text(command))
        print(f"Error: {result.error}", file=sys.stderr)
        raise typer.Exit(code=1)
    print(_describe(commands, reused=result.outputs[REUSED_OUTPUT] is True))


def _command_results(result: ActionResult) -> list[CommandResult]:
    raw = cast("list[object]", result.outputs.get(COMMANDS_OUTPUT, []))
    return [CommandResult.model_validate(item) for item in raw]


def _failure_text(command: CommandResult) -> str:
    return f"FAILED: {command.command} ({command.reason})\n{command.output_tail}".rstrip()


def _describe(commands: list[CommandResult], *, reused: bool) -> str:
    """What the action did, for the harness to read."""
    if not commands:
        return NO_CHECKS_TEXT
    suffix = " (reused the passing record of this code)" if reused else ""
    return f"{len(commands)} passed{suffix}"
