"""What the end of a run says about continuing it (slice 481 D3).

Printed when ``sq run`` ends, and when a new ``sq run`` matches a paused run that a plain
resume must not pick up. The options and the pause are those of ``sq runs wait --json``.
"""

from __future__ import annotations

from pathlib import Path

import typer
from rich.text import Text

from squadron.cli.run_views import RESUME_PROBLEM_MARKERS, print_lines
from squadron.config.keys import DOCUMENT_MAX_LINES_KEY
from squadron.pipeline.batch_report import BatchReport
from squadron.pipeline.convergence import NotConvergingPause
from squadron.pipeline.executor import ExecutionStatus
from squadron.pipeline.pause_kind import CheckpointKind
from squadron.pipeline.resume_options import ResumeOption, resume_options
from squadron.pipeline.run_document import checkpoint_document, unfinished_pause_document
from squadron.pipeline.run_outcome import warn_of_problem
from squadron.pipeline.run_resume import (
    DefinitionCache,
    ResumeProblem,
    resolve_resume,
    run_definition_loader,
)
from squadron.pipeline.state import RESUMABLE_STATUSES, RunState

_SPLIT_ADVICE = (
    "Over the limit. Split this slice into smaller slices in its slice plan and "
    "run each one; do not resume this run."
)


def print_recovery(state: RunState, runs_dir: Path, unrecorded_directory: Path) -> None:
    """Print why the ended run *state* stopped and every way to continue it.

    Its own pipeline is loaded, as for the JSON, never one the caller has: a plain
    ``sq run`` can match a paused run of another checkout. *unrecorded_directory* is where
    the pipeline of a run without a directory is looked up.
    """
    definitions = DefinitionCache(run_definition_loader(unrecorded_directory))
    resume, problem = resolve_resume(state, runs_dir, definitions, BatchReport.load, None)
    pause = checkpoint_document(state, None) or unfinished_pause_document(state, resume, None)
    if pause is not None:
        print_lines([Text(line) for line in _pause_lines(state, pause)])
    options = resume_options(state, resume)
    if options:
        print_lines([_option_line(option) for option in options])
    elif options is not None:
        print_lines([Text(_SPLIT_ADVICE)])
    elif state.status in RESUMABLE_STATUSES:
        typer.echo(_unknown_options_error(state, problem, definitions), err=True)
    elif problem is not None:
        # A completed batch that may have open items: no error, as the run itself is done.
        warn_of_problem(problem, state, definitions)


def _option_line(option: ResumeOption) -> Text:
    return Text.assemble(f"{option.description}: ", (option.command, "bold"))


def _unknown_options_error(
    state: RunState, problem: ResumeProblem | None, definitions: DefinitionCache
) -> str:
    marker = RESUME_PROBLEM_MARKERS[problem] if problem is not None else "<unknown>"
    cause = definitions.failures.get(state.load_target)
    detail = f"{marker}: {cause}" if cause is not None else marker
    return f"Error: cannot tell how to continue run {state.run_id} {detail}"


def _pause_lines(state: RunState, pause: dict[str, object]) -> list[str]:
    """What the run was asked, or why it stopped, with the review behind it."""
    recorded = state.checkpoint
    lines: list[str] = []
    match pause["kind"]:
        case CheckpointKind.AGENT_QUESTION:
            return [f"Agent is waiting for an answer: {pause['question']}"]
        case CheckpointKind.PARENT_CONFLICT:
            lines.append(str(pause["question"]))
        case CheckpointKind.NOT_CONVERGING if recorded is not None:
            lines.append(f"{recorded.reason[:1].upper()}{recorded.reason[1:]}.")
            stalled = recorded.not_converging_pause()
            if stalled is not None:
                lines += [*_counts_table(stalled), _document_line(stalled)]
        case _ if state.status != ExecutionStatus.PAUSED.value:
            # The steps listed above it are those of the resume that failed.
            return [f"Step {pause['step']} paused earlier: {pause['message'] or pause['reason']}"]
        case _:
            return []
    if pause["review_file"] is not None:
        lines.append(f"Review: {pause['review_file']}")
    return lines


def _counts_table(pause: NotConvergingPause) -> list[str]:
    """One row of finding counts per compared review, earlier first."""
    severities = list(pause.compared_reviews[0].counts)
    rows = [["verdict", *(name.upper() for name in severities)]]
    rows += [
        [review.verdict, *(str(review.counts[name]) for name in severities)]
        for review in pause.compared_reviews
    ]
    widths = [max(len(cell) for cell in column) + 2 for column in zip(*rows, strict=True)]
    return ["  " + "".join(map(str.ljust, row, widths)).rstrip() for row in rows]


def _document_line(pause: NotConvergingPause) -> str:
    """The reviewed document's size against the configured limit (slice 952 D7)."""
    if pause.document_path is None:
        return "Document: (no input file recorded)"
    size = "line count unavailable" if pause.document_lines is None else f"{pause.document_lines} lines"
    limit = (
        f"no limit set: {DOCUMENT_MAX_LINES_KEY}"
        if pause.max_lines is None
        else f"limit {pause.max_lines}"
    )
    return f"Document: {pause.document_path}: {size} ({limit})."
