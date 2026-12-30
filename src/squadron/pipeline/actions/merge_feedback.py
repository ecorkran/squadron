"""The prompt of a ``feedback: merge`` dispatch: what kept the last round from merging (204 D6).

It is built from the last round's results alone, so a resumed run, whose results come back
from run state as plain dicts, asks for the same fixes.
"""

from __future__ import annotations

import logging
from collections.abc import Sequence
from pathlib import Path
from typing import cast

from squadron.pipeline.actions import ActionType
from squadron.pipeline.actions.checks import COMMANDS_OUTPUT, CREATED_FILES_OUTPUT
from squadron.pipeline.actions.findings_block import findings_block
from squadron.pipeline.actions.review_outputs import latest_review, review_file
from squadron.pipeline.checks import CommandResult
from squadron.pipeline.merge_gate import GATE_PROBLEMS_OUTPUT, GateProblemKind
from squadron.pipeline.models import ActionContext, ActionResult
from squadron.review.saved_review import SavedReviewError, read_saved_review

_logger = logging.getLogger(__name__)

#: Why a ``feedback: merge`` dispatch is skipped.
NOTHING_TO_FIX = "nothing to fix before the merge"

#: The rule of the pipelines' revise steps, for a reply that answers no numbered finding.
BINDING_DOCUMENTS = (
    "The slice design and task file are binding for this code. The current git branch name "
    "starts with the slice index; the design is in project-documents/user/slices/ and the task "
    "file(s) in project-documents/user/tasks/, in the files whose names start with that index. "
    "Before you change anything for a problem below, read what they say about the code it "
    "names. When a fix would contradict something they state (a signature, a field, an error "
    "behavior, a command, code they say to leave unchanged), keep the code as they state it and "
    "quote that line in your reply. Never edit the design or task file to make a fix fit. "
    "These rules come before the general guidance below."
)

_FIX_COMMANDS = (
    "This branch cannot merge while the project's check commands fail. Fix what each failure "
    "below shows, in the code. Do not weaken, skip or delete a check to make it pass."
)

_CREATED_FILES = (
    "The check commands created these files. They are committed with the branch unless you act: "
    "add each one to .gitignore, delete it, or keep it because it belongs to the project."
)


def merge_prompt(context: ActionContext) -> str | None:
    """What a model must fix before the slice can merge; ``None`` when there is nothing.

    A command that could not start is left out: no change to the code can help it.
    """
    results = list(context.prior_outputs.values())
    parts = [*_checks_parts(_latest(results, ActionType.CHECKS)), *_review_parts(results, context.cwd)]
    return "\n\n".join([BINDING_DOCUMENTS, *parts]) if parts else None


def _latest(results: Sequence[ActionResult], action_type: ActionType) -> ActionResult | None:
    return next((r for r in reversed(results) if r.action_type == action_type), None)


def _checks_parts(checks: ActionResult | None) -> list[str]:
    if checks is None:
        return []
    commands = cast("list[object]", checks.outputs.get(COMMANDS_OUTPUT, []))
    created = cast("list[str]", checks.outputs.get(CREATED_FILES_OUTPUT, []))
    failed = [
        result
        for result in map(CommandResult.model_validate, commands)
        if result.started and not result.passed
    ]
    parts: list[str] = []
    if failed:
        parts += [_FIX_COMMANDS, *map(_failed_command, failed)]
    if created:
        parts.append("\n".join([_CREATED_FILES, *(f"- `{path}`" for path in created)]))
    return parts


def _failed_command(result: CommandResult) -> str:
    output = f"The end of its output:\n\n{result.output_tail}" if result.output_tail else "No output."
    return f"`{result.command}` failed ({result.reason}). {output}"


def _review_parts(results: Sequence[ActionResult], cwd: str) -> list[str]:
    """The latest review's findings, when the last merge was refused for its verdict."""
    branch = _latest(results, ActionType.BRANCH)
    kinds = cast("list[str]", branch.outputs.get(GATE_PROBLEMS_OUTPUT, [])) if branch else []
    review = latest_review(results)
    if GateProblemKind.VERDICT not in kinds or review is None or not review.findings:
        return []
    return [] if _pm_accepted(review, cwd) else [findings_block(review)]


def _pm_accepted(review: ActionResult, cwd: str) -> bool:
    """Whether the Project Manager accepted the review after it ran: only its file says so."""
    path = review_file(review)
    if path is None:
        return False
    try:
        return read_saved_review(Path(cwd) / path)["pm_accepted"] is not None
    except SavedReviewError as exc:
        # The findings are still open as far as anyone knows, so they are sent.
        _logger.warning("cannot tell whether the review was accepted: %s", exc)
        return False
