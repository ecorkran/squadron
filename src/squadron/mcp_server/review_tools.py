"""The tools for saved reviews and what was done about their findings (slice 483 D2 to D7)."""

from __future__ import annotations

from typing import Annotated, cast

from pydantic import Field

from squadron.mcp_server.tool_spec import (
    JUDGE_MODEL_TEXT,
    READ_ONLY,
    REPLACES_A_RECORD,
    Directory,
    Document,
    NonBlank,
    OneOf,
    ToolArguments,
    ToolErrorKind,
    ToolFailure,
    ToolSpec,
    in_thread,
)
from squadron.metrology.errors import MetrologyIdentityError, MetrologyStoreError
from squadron.metrology.review_outcome_edit import (
    OutcomeRefusedError,
    set_finding_outcome,
    with_outcomes,
)
from squadron.metrology.review_outcome_models import OutcomeFinding
from squadron.metrology.review_outcome_store import metrology_outcome_store
from squadron.review.outcomes.vocabulary import (
    ANSWERABLE_OUTCOMES,
    OUTCOME_MEANINGS,
    AuthorOutcome,
)
from squadron.review.saved_review import SavedReview, SavedReviewError, read_saved_review

#: Claude Code puts a result over 50,000 characters into a file, which not every agent can read.
TEXT_LIMIT = 40_000

ReviewFile = Annotated[
    str, Field(description="A saved review: an absolute path, or one relative to directory.")
]


class ReadReviewArguments(ToolArguments):
    directory: Directory
    review_file: ReviewFile


async def _read_review(arguments: ReadReviewArguments) -> Document:
    return await in_thread(lambda: _review_document(arguments), finish_if_cancelled=False)


def _review_document(arguments: ReadReviewArguments) -> Document:
    directory = arguments.directory
    try:
        review = read_saved_review(directory / arguments.review_file)
    except SavedReviewError as exc:
        raise ToolFailure(ToolErrorKind.REVIEW_UNREADABLE, str(exc)) from exc
    document = with_outcomes(review, metrology_outcome_store(str(directory)), directory)
    text = document["text"]
    return {
        **cast("Document", document),
        "text": text[:TEXT_LIMIT],
        "text_truncated": len(text) > TEXT_LIMIT,
    }


READ_REVIEW = ToolSpec(
    name="read_review",
    details=(
        "review_file is a path from the reviews of check_run, and directory is then the run's "
        "working_directory. findings lists every finding; outcome says what was done about it and "
        "has the number for record_finding_outcome, or is null when nothing is recorded. text is "
        f"the review itself, cut at {TEXT_LIMIT} characters; text_truncated says so. "
        f"{JUDGE_MODEL_TEXT}"
    ),
    arguments=ReadReviewArguments,
    output_keys=tuple(SavedReview.__annotations__),
    hints=READ_ONLY,
    run=_read_review,
)


class RecordFindingOutcomeArguments(ToolArguments):
    directory: Directory
    review_file: ReviewFile
    number: Annotated[int, Field(description="The number in the finding's outcome (read_review).")]
    outcome: Annotated[AuthorOutcome, OneOf(ANSWERABLE_OUTCOMES)]
    reason: Annotated[NonBlank, Field(description="Why, in one line.")]


async def _record_finding_outcome(arguments: RecordFindingOutcomeArguments) -> Document:
    return await in_thread(lambda: _recorded_finding(arguments), finish_if_cancelled=True)


def _recorded_finding(arguments: RecordFindingOutcomeArguments) -> Document:
    try:
        finding = set_finding_outcome(
            metrology_outcome_store(str(arguments.directory)),
            arguments.directory,
            arguments.review_file,
            arguments.number,
            arguments.outcome,
            arguments.reason,
        )
    except OutcomeRefusedError as exc:
        raise ToolFailure(ToolErrorKind.OUTCOME_REFUSED, str(exc)) from exc
    except (MetrologyIdentityError, MetrologyStoreError, OSError) as exc:
        raise ToolFailure(ToolErrorKind.STORE_FAILED, str(exc)) from exc
    return finding.model_dump(mode="json")


_MEANINGS = "; ".join(f"{outcome}: {OUTCOME_MEANINGS[outcome]}" for outcome in ANSWERABLE_OUTCOMES)

RECORD_FINDING_OUTCOME = ToolSpec(
    name="record_finding_outcome",
    details=(
        "For a finding that no reviser of the run answered; one that was answered is refused, and "
        "so is a review without a record, or a file that a later review replaced. An outcome "
        f"recorded here earlier is replaced. The outcomes: {_MEANINGS}. "
        f"The result is the finding as recorded. {JUDGE_MODEL_TEXT}"
    ),
    arguments=RecordFindingOutcomeArguments,
    output_keys=tuple(OutcomeFinding.model_fields),
    hints=REPLACES_A_RECORD,
    run=_record_finding_outcome,
    # Cut off, a write could be reported as failed and then be done.
    server_time_limit=False,
)
