"""The kept-findings rule over a two-comb chain (slice 434, D5)."""

from __future__ import annotations

from squadron.core.finding_categories import ReviewCategory
from squadron.metrology.recall_run_models import CombDecision, CombVerdict
from squadron.recipes.kept_findings import (
    apply_comb,
    apply_verifier,
    chain_result,
    comb_input,
    decisions_by_finding,
    pass_through,
    split_by_category,
    verifiable,
)
from squadron.review.coverage import COVERAGE_CATEGORY
from tests.recipes.support import recall_finding

KEEP = CombDecision(verdict=CombVerdict.KEEP)
DROP = CombDecision(verdict=CombVerdict.DROP)


def test_keep_drop_undecided_over_a_two_comb_chain() -> None:
    f1, f2, f3, f4 = (recall_finding(i) for i in range(1, 5))
    first = apply_comb([f1, f2, f3, f4], {"F1": KEEP, "F2": DROP, "F4": KEEP})
    assert (first.kept, first.dropped, first.undecided) == ((f1, f4), (f2,), (f3,))
    second_input = first.kept
    assert f3 not in second_input  # undecided is not sent to the next comb
    second = apply_comb(second_input, {"F1": DROP})
    assert (second.kept, second.dropped, second.undecided) == ((), (f1,), (f4,))
    assert chain_result([f1, f2, f3, f4], [first, second]) == (f3, f4)


def test_note_and_pass_are_never_combed() -> None:
    concern, fail = recall_finding(1, "CONCERN"), recall_finding(2, "FAIL")
    note, passed = recall_finding(3, "NOTE"), recall_finding(4, "PASS")
    split = comb_input([concern, note, fail, passed])
    assert split.scored == (concern, fail)
    assert split.unscored == (note, passed)


def test_empty_input_gives_empty_steps() -> None:
    step = apply_comb([], {})
    assert (step.kept, step.dropped, step.undecided) == ((), (), ())
    assert chain_result([], [step]) == ()
    assert chain_result([recall_finding(1)], []) == (recall_finding(1),)


def test_positional_decisions_map_to_finding_ids() -> None:
    f3, f7 = recall_finding(3), recall_finding(7)
    mapped = decisions_by_finding([f3, f7], {"F1": DROP, "F2": KEEP})
    assert mapped == {"F3": DROP, "F7": KEEP}


def test_failed_comb_passes_its_input_through() -> None:
    f1 = recall_finding(1)
    assert pass_through([f1]).kept == (f1,)


CORRECT, TEST_DEBT = ReviewCategory.CORRECTNESS, ReviewCategory.TEST_DEBT
OTHER = ReviewCategory.OTHER


def test_split_listed_unlisted_and_other_categories() -> None:
    listed = recall_finding(1, "CONCERN", CORRECT)
    unlisted = recall_finding(2, "FAIL", TEST_DEBT)
    invented = recall_finding(3, "CONCERN", OTHER)  # an invented string normalizes to other
    gating, not_gating = split_by_category([listed, unlisted, invented], [CORRECT])
    assert gating == (listed,)
    assert not_gating == (unlisted, invented)


def test_split_no_category_is_gating_and_note_pass_are_untouched() -> None:
    uncategorized = recall_finding(1, "CONCERN")
    note = recall_finding(2, "NOTE", TEST_DEBT)
    passed = recall_finding(3, "PASS", OTHER)
    unlisted = recall_finding(4, "CONCERN", TEST_DEBT)
    gating, not_gating = split_by_category([uncategorized, note, unlisted, passed], [CORRECT])
    assert gating == (uncategorized, note, passed)  # order preserved
    assert not_gating == (unlisted,)


def test_split_without_a_filter_keeps_everything_gating() -> None:
    findings = [recall_finding(1, "CONCERN", TEST_DEBT), recall_finding(2, "FAIL", OTHER)]
    assert split_by_category(findings, None) == (tuple(findings), ())


def test_verifiable_is_the_ungrouped_concerns_in_order() -> None:
    severities = ("CONCERN", "FAIL", "NOTE", "PASS", "CONCERN", "CONCERN")
    findings = [recall_finding(i, severity) for i, severity in enumerate(severities, start=1)]

    assert [f.finding_id for f in verifiable(findings, {"F5"})] == ["F1", "F6"]


def test_verifiable_with_no_groups_is_every_concern_in_order() -> None:
    findings = [recall_finding(3), recall_finding(1), recall_finding(2)]

    assert [f.finding_id for f in verifiable(findings, set())] == ["F3", "F1", "F2"]


def test_only_a_drop_disputes_a_finding() -> None:
    f1, f2, f3, f4 = (recall_finding(i) for i in range(1, 5))
    undecided = CombDecision(verdict=CombVerdict.UNDECIDED)

    disputed = apply_verifier([f1, f2, f3, f4], {"F1": KEEP, "F2": DROP, "F3": undecided})

    assert disputed == (f2,)


def test_squadrons_coverage_finding_always_gates() -> None:
    """It says that the review read too little, which no category filter may hide (#478)."""
    coverage = recall_finding(1, category=ReviewCategory.OTHER).model_copy(
        update={"raw_category": COVERAGE_CATEGORY}
    )

    assert split_by_category([coverage], [CORRECT]) == ((coverage,), ())
