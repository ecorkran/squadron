"""The closed sets a recorded review outcome is made of (slice 955, D2, D4)."""

from __future__ import annotations

from enum import StrEnum


class AuthorOutcome(StrEnum):
    """What the author did with one finding."""

    FIXED = "fixed"
    WRONG = "wrong"
    INTENDED = "intended"
    NOT_WORTH_FIXING = "not-worth-fixing"
    UNKNOWN = "unknown"
    UNANSWERED = "unanswered"


#: One line per value. The revise prompt reads the meanings of the answerable ones.
OUTCOME_MEANINGS: dict[AuthorOutcome, str] = {
    AuthorOutcome.FIXED: (
        "you changed the artifact to resolve the finding (in a document this covers "
        "Decide, Test and Cut)"
    ),
    AuthorOutcome.WRONG: "what the finding claims is not true of the artifact",
    AuthorOutcome.INTENDED: (
        "what it describes is true and is what the design or requirement calls for"
    ),
    AuthorOutcome.NOT_WORTH_FIXING: "it is true and not intended, and you left it",
    AuthorOutcome.UNKNOWN: "an answer line whose outcome is not one of the four answers",
    AuthorOutcome.UNANSWERED: "no answer line",
}

#: The values an author may answer with; the other two are recorded states.
ANSWERABLE_OUTCOMES: tuple[AuthorOutcome, ...] = (
    AuthorOutcome.FIXED,
    AuthorOutcome.WRONG,
    AuthorOutcome.INTENDED,
    AuthorOutcome.NOT_WORTH_FIXING,
)


class OutcomeSource(StrEnum):
    """Who recorded an outcome."""

    REVISER = "reviser"
    AFTER_RUN = "after_run"


class FixCheck(StrEnum):
    """Whether a ``fixed`` answer's cited file changed (D4)."""

    TOUCHED = "touched"
    UNTOUCHED = "untouched"
    NOT_CHECKED = "not_checked"
