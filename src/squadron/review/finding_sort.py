"""The judge's answer for each finding of a PR review (slice 390, D5).

A leaf: ``postable_review`` holds a ``FindingSort``, so nothing here imports it, and
nothing imports ``recipes`` or ``codehost``.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum


class SortAnswer(StrEnum):
    """What to do with a finding. ``UNDECIDED`` is the judge giving no answer for it."""

    BLOCK = "BLOCK"
    FIX = "FIX"
    SKIP = "SKIP"
    DROP = "DROP"
    UNDECIDED = "UNDECIDED"


#: What a posted finding says in place of a reason when the judge gave no answer for it.
NO_ANSWER_REASON = "The judge gave no answer; treated as worth fixing."


@dataclass(frozen=True)
class SortDecision:
    """The answer for one finding, with the judge's reason when it gave one."""

    answer: SortAnswer
    reason: str | None = None

    @property
    def treated_as(self) -> SortAnswer:
        """The answer that is acted on: a finding with none is worth fixing (D10)."""
        return SortAnswer.FIX if self.answer is SortAnswer.UNDECIDED else self.answer

    @property
    def posted_reason(self) -> str | None:
        """The reason as the pull request shows it, or ``None`` when the judge gave none."""
        return NO_ANSWER_REASON if self.answer is SortAnswer.UNDECIDED else self.reason


@dataclass(frozen=True)
class FindingSort:
    """Every sent finding's decision by the review's own id, in the review's order."""

    model: str
    decisions: Mapping[str, SortDecision]

    def treated_as(self, finding_id: str) -> SortAnswer | None:
        """The answer acted on for a finding, or ``None`` for one that was not sent."""
        decision = self.decisions.get(finding_id)
        return None if decision is None else decision.treated_as
