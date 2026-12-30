"""What authors did with review findings, counted per recipe, reviewer and category (955 D7).

Rows and rendering over the ``review_outcomes`` records. Every row is also keyed by review
template: a design review's findings and a code review's are not comparable.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from enum import StrEnum

from squadron.metrology.review_outcome_models import OutcomeFinding, ReviewOutcomes
from squadron.recipes.recipe_record import recipe_label
from squadron.review.outcomes.vocabulary import (
    ANSWERABLE_OUTCOMES,
    AuthorOutcome,
    FixCheck,
    OutcomeSource,
)


class OutcomeColumn(StrEnum):
    """The outcome columns, in table order. Disjoint: a row's columns sum to its findings."""

    FIXED = "Fixed"
    FIXED_UNTOUCHED = "Fixed (cited file untouched)"
    WRONG = "Wrong"
    INTENDED = "Intended"
    NOT_WORTH_FIXING = "Not worth fixing"
    UNKNOWN = "Unknown"
    UNANSWERED = "Unanswered"


#: The column of each outcome; ``fixed`` moves to ``FIXED_UNTOUCHED`` by its fix check.
_COLUMNS = {
    AuthorOutcome.FIXED: OutcomeColumn.FIXED,
    AuthorOutcome.WRONG: OutcomeColumn.WRONG,
    AuthorOutcome.INTENDED: OutcomeColumn.INTENDED,
    AuthorOutcome.NOT_WORTH_FIXING: OutcomeColumn.NOT_WORTH_FIXING,
    AuthorOutcome.UNKNOWN: OutcomeColumn.UNKNOWN,
    AuthorOutcome.UNANSWERED: OutcomeColumn.UNANSWERED,
}

#: Joins the reviewers of a finding more than one raised, so it is counted once (D6).
_REVIEWER_JOIN = " + "
_NO_CATEGORY = "(none)"

NO_RECORDS = "No records: no review outcome record matches."

_CLAIM_LINES = (
    "An outcome is the reviser's, a person's or the monitor's own answer; nothing checked "
    "'wrong', 'intended' or 'not worth fixing'.",
    f"'{OutcomeColumn.FIXED_UNTOUCHED.value}' also covers a fix made in another file.",
    "Findings a recipe did not gate are not counted.",
)

_KeyOf = Callable[[ReviewOutcomes, OutcomeFinding], str]


def _recipe_key(record: ReviewOutcomes, finding: OutcomeFinding) -> str:
    if record.recipe is not None and record.recipe_hash is not None:
        return recipe_label(record.recipe, record.recipe_hash)
    # A single-model review: its one alias.
    return _reviewer_key(record, finding)


def _reviewer_key(_record: ReviewOutcomes, finding: OutcomeFinding) -> str:
    return _REVIEWER_JOIN.join(finding.reviewers)


def _category_key(_record: ReviewOutcomes, finding: OutcomeFinding) -> str:
    return finding.category or _NO_CATEGORY


#: The three tables: the key column's header and how a finding's key is read.
_GROUPINGS: tuple[tuple[str, _KeyOf], ...] = (
    ("Recipe", _recipe_key),
    ("Reviewer", _reviewer_key),
    ("Category", _category_key),
)


@dataclass(frozen=True)
class OutcomeRow:
    template: str
    key: str
    #: Records with at least one finding in this row.
    reviews: int
    counts: Counter[OutcomeColumn]
    #: Findings with one of the four answers.
    answered: int

    @property
    def findings(self) -> int:
        return sum(self.counts.values())


def _column(finding: OutcomeFinding) -> OutcomeColumn:
    if finding.outcome is AuthorOutcome.FIXED and finding.fix_check is FixCheck.UNTOUCHED:
        return OutcomeColumn.FIXED_UNTOUCHED
    return _COLUMNS[finding.outcome]


def outcome_rows(
    records: Sequence[ReviewOutcomes], key_of: _KeyOf, *, carried: bool = False
) -> list[OutcomeRow]:
    """One row per template and key, sorted by both.

    Counts the findings a review raised, or with ``carried`` only those it carried from an
    earlier round: a carried finding is a second record of one finding, never a new one (954 D8).
    """
    grouped: dict[tuple[str, str], list[tuple[str, OutcomeFinding]]] = {}
    for record in records:
        for finding in record.findings:
            if finding.carried is not carried:
                continue
            row_key = (record.template, key_of(record, finding))
            grouped.setdefault(row_key, []).append((record.record_id, finding))
    return [
        OutcomeRow(
            template=template,
            key=key,
            reviews=len({record_id for record_id, _ in found}),
            counts=Counter(_column(finding) for _, finding in found),
            answered=sum(finding.outcome in ANSWERABLE_OUTCOMES for _, finding in found),
        )
        for (template, key), found in sorted(grouped.items())
    ]


def _table(header: str, rows: Sequence[OutcomeRow]) -> list[str]:
    columns = ["Template", header, "Reviews", "Findings"]
    columns += [column.value for column in OutcomeColumn] + ["Wrong of answered"]
    lines = ["| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)]
    for row in rows:
        cells = [row.template, row.key, str(row.reviews), str(row.findings)]
        cells += [str(row.counts[column]) for column in OutcomeColumn]
        cells.append(f"{row.counts[OutcomeColumn.WRONG]}/{row.answered}")
        lines.append("| " + " | ".join(cells) + " |")
    return lines


CARRIED_HEADING = "Carried findings"


def render_outcomes(records: Sequence[ReviewOutcomes]) -> str:
    """The heading and the three tables, then the carried findings' table when there are any,
    or the no-records line."""
    if not records:
        return NO_RECORDS
    findings = [finding for record in records for finding in record.findings if not finding.carried]
    after_run = sum(finding.source is OutcomeSource.AFTER_RUN for finding in findings)
    lines = [
        f"Review outcomes: {len(records)} records (one per review), {len(findings)} findings, "
        f"{after_run} answered after the run.",
        *_CLAIM_LINES,
    ]
    for header, key_of in _GROUPINGS:
        lines += ["", *_table(header, outcome_rows(records, key_of))]
    carried = outcome_rows(records, _recipe_key, carried=True)
    if carried:
        lines += ["", f"{CARRIED_HEADING}: findings an earlier round raised, still open.", ""]
        lines += _table(_GROUPINGS[0][0], carried)
    return "\n".join(lines)
