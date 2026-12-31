"""The kept-findings rule over a reviewer's findings and its comb chain (slice 434, D5).

A CONCERN or FAIL finding is **kept** when every comb in the chain decided KEEP, or left
it ``UNDECIDED``. An undecided finding is never dropped and is not sent to the next comb.
NOTE and PASS findings are never combed. Pure functions: no I/O, no model call.

Slice 437 adds ``split_by_category``: the recipe's category filter, the only place a
finding's category is compared with the kept list (D5).

Slice 953 adds ``verifiable`` and ``apply_verifier``: which findings a verifier is sent
(D2) and which of them it disputes (D3).
"""

from __future__ import annotations

from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass

from squadron.core.finding_categories import ReviewCategory
from squadron.metrology.recall_run_models import CombDecision, CombVerdict, RecallFinding
from squadron.recipes.comb_call import finding_id_at
from squadron.review.coverage import COVERAGE_CATEGORY
from squadron.review.models import SCORED_SEVERITIES, Severity


@dataclass(frozen=True)
class CombInput:
    """A reviewer's findings split into what a chain combs and what it never sees."""

    scored: tuple[RecallFinding, ...]
    unscored: tuple[RecallFinding, ...]


@dataclass(frozen=True)
class CombStep:
    """One comb's effect on its input: KEEP continues, DROP stops, UNDECIDED is kept."""

    kept: tuple[RecallFinding, ...]
    dropped: tuple[RecallFinding, ...]
    undecided: tuple[RecallFinding, ...]


def comb_input(findings: Sequence[RecallFinding]) -> CombInput:
    """CONCERN/FAIL findings start the chain; NOTE/PASS are returned separately."""
    scored = tuple(f for f in findings if f.severity in SCORED_SEVERITIES)
    unscored = tuple(f for f in findings if f.severity not in SCORED_SEVERITIES)
    return CombInput(scored=scored, unscored=unscored)


def split_by_category(
    findings: Sequence[RecallFinding], keep: Sequence[ReviewCategory] | None
) -> tuple[tuple[RecallFinding, ...], tuple[RecallFinding, ...]]:
    """Split findings into (gating, not gating) by the recipe's ``keep_categories``.

    Only CONCERN and FAIL findings can be not gating. A finding with no category is
    gating: an omitted category says nothing about the kind of defect, and the gate must
    not lose a defect to an omission. Squadron's own coverage finding is gating too: it says
    that the review read too little (#478). ``keep`` of ``None`` means no filter.
    """
    if keep is None:
        return tuple(findings), ()
    gating: list[RecallFinding] = []
    not_gating: list[RecallFinding] = []
    for finding in findings:
        is_filtered_out = (
            finding.severity in SCORED_SEVERITIES
            and finding.category is not None
            and finding.category not in keep
            and finding.raw_category != COVERAGE_CATEGORY
        )
        (not_gating if is_filtered_out else gating).append(finding)
    return tuple(gating), tuple(not_gating)


def decisions_by_finding[D](
    findings: Sequence[RecallFinding], positional: Mapping[str, D]
) -> dict[str, D]:
    """Map a comb's decisions, keyed by the ``F1..Fn`` it was shown, to the findings' ids.

    The PR judge's answers are mapped the same way (390), so the decision type is open.
    """
    return {
        finding.finding_id: positional[finding_id_at(index)]
        for index, finding in enumerate(findings)
        if finding_id_at(index) in positional
    }


def apply_comb(findings: Sequence[RecallFinding], decisions: Mapping[str, CombDecision]) -> CombStep:
    """Split one comb's input by its decisions (keyed by finding id); no decision is UNDECIDED."""
    kept: list[RecallFinding] = []
    dropped: list[RecallFinding] = []
    undecided: list[RecallFinding] = []
    for finding in findings:
        decision = decisions.get(finding.finding_id)
        verdict = decision.verdict if decision is not None else CombVerdict.UNDECIDED
        match verdict:
            case CombVerdict.KEEP:
                kept.append(finding)
            case CombVerdict.DROP:
                dropped.append(finding)
            case CombVerdict.UNDECIDED:
                undecided.append(finding)
    return CombStep(kept=tuple(kept), dropped=tuple(dropped), undecided=tuple(undecided))


def pass_through(findings: Sequence[RecallFinding]) -> CombStep:
    """A failed comb: its whole input continues uncombed, as if kept."""
    return CombStep(kept=tuple(findings), dropped=(), undecided=())


def chain_result(
    initial: Sequence[RecallFinding], steps: Sequence[CombStep]
) -> tuple[RecallFinding, ...]:
    """The kept set after the chain, in the reviewer's order: everything the last comb still
    kept plus every finding any comb left undecided. No steps keeps the whole input."""
    if not steps:
        return tuple(initial)
    kept_ids = {f.finding_id for f in steps[-1].kept}
    kept_ids.update(f.finding_id for step in steps for f in step.undecided)
    return tuple(f for f in initial if f.finding_id in kept_ids)


def verifiable(
    findings: Sequence[RecallFinding], grouped_ids: Collection[str]
) -> tuple[RecallFinding, ...]:
    """The CONCERN findings of one reviewer run that no dedupe group holds (953 D2).

    *grouped_ids* are the ids of this run's findings that another run raised too; those
    and FAIL findings are never sent to a verifier.
    """
    return tuple(
        f for f in findings if f.severity == Severity.CONCERN.value and f.finding_id not in grouped_ids
    )


def apply_verifier(
    findings: Sequence[RecallFinding], decisions: Mapping[str, CombDecision]
) -> tuple[RecallFinding, ...]:
    """The findings the verifier answered DROP (953 D3): no other answer, and no missing
    one, disputes a finding."""
    return tuple(
        f
        for f in findings
        if (decision := decisions.get(f.finding_id)) is not None
        and decision.verdict is CombVerdict.DROP
    )
