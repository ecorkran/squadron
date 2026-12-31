"""One merged review from a recipe's stages (slice 434, D5, D6)."""

from __future__ import annotations

import dataclasses
from pathlib import Path

import pytest

from squadron.core.finding_categories import ReviewCategory
from squadron.core.models import Effort
from squadron.metrology.recall_run_models import (
    CombDecision,
    CombVerdict,
    RecallFinding,
    StageKind,
    StageOutcome,
)
from squadron.models import aliases
from squadron.recipes.recipe import Recipe, ReviewerOptions, load_recipe
from squadron.recipes.recipe_merge import (
    INCOMPLETE_FAIL_NOTE,
    INCOMPLETE_UNKNOWN_NOTE,
    NOT_GATING_HEADING,
    RECIPE_SECTION_HEADING,
    REVIEWER_EFFORT_LINE,
    merge_recipe,
)
from squadron.recipes.recipe_outcome import (
    DisputedFinding,
    RecipeOutcome,
    RecipeProgress,
    RecipeStageResult,
    ReviewerOutcome,
)
from squadron.recipes.recipe_search import shipped_recipes_dir
from squadron.review.coverage import COVERAGE_CATEGORY
from squadron.review.models import CommandRun, ReviewFinding, ReviewResult, Severity, Verdict
from squadron.review.parsers import parse_review_output
from squadron.review.persistence import NO_GATING_FINDINGS_LINE, format_review_markdown
from tests.recipes.support import (
    Scripted,
    ScriptedReviewCall,
    decisions_text,
    provider_error,
    recall_finding,
    review_finding,
    review_result,
    run_scripted,
    stage,
)

A1, A2 = review_finding("a1"), review_finding("a2-dropped")
A_NOTE = review_finding("a-note", Severity.NOTE)
B1 = review_finding("b1", Severity.FAIL)


def comb(*pairs: tuple[str, str]) -> Scripted:
    return review_result([], Verdict.PASS, raw=decisions_text(*pairs), cost=0.002)


def _script(**overrides: list[Scripted]) -> dict[str, list[Scripted]]:
    script: dict[str, list[Scripted]] = {
        "rev-a": [review_result([A1, A2, A_NOTE])],
        "rev-b": [review_result([B1], Verdict.FAIL)],
        "comb-1": [comb(("F1", "KEEP"), ("F2", "DROP")), comb(("F1", "KEEP"))],
        "comb-2": [comb(("F1", "KEEP")), comb(("F1", "KEEP"))],
    }
    script.update(overrides)
    return script


def _merge(recipe: Recipe, tmp_path: Path, **overrides: list[Scripted]) -> ReviewResult:
    outcome = run_scripted(recipe, ScriptedReviewCall(_script(**overrides)), tmp_path)
    return merge_recipe(outcome, recipe.name, "code", {"diff": "HEAD~1"})


def test_order_marks_and_renumbering(recipe: Recipe, tmp_path: Path) -> None:
    result = _merge(recipe, tmp_path)
    assert [f.title for f in result.findings] == ["a1", "b1", "a-note"]
    assert result.findings[0].description.endswith("Reviewer: rev-a")
    assert result.findings[1].description.endswith("Reviewer: rev-b")
    assert [sf.id for sf in result.structured_findings] == ["F001", "F002", "F003"]
    assert result.verdict is Verdict.FAIL
    assert result.recipe is not None and result.recipe.complete


def test_pass_when_every_concern_was_dropped_although_reviewers_stated_concerns(
    recipe: Recipe, tmp_path: Path
) -> None:
    result = _merge(
        recipe,
        tmp_path,
        **{
            "rev-b": [review_result([review_finding("b-concern")])],
            "comb-1": [comb(("F1", "DROP"), ("F2", "DROP")), comb(("F1", "DROP"))],
        },
    )
    assert result.verdict is Verdict.PASS
    assert [f.title for f in result.findings] == ["a-note"]


def test_incomplete_with_nothing_kept_is_unknown(recipe: Recipe, tmp_path: Path) -> None:
    result = _merge(
        recipe,
        tmp_path,
        **{"rev-a": [provider_error()], "comb-1": [comb(("F1", "DROP"))]},
    )
    assert result.verdict is Verdict.UNKNOWN
    assert result.recipe is not None and not result.recipe.complete
    assert INCOMPLETE_UNKNOWN_NOTE in result.recipe.stage_section


def test_incomplete_with_concern_kept_is_fail_with_the_section_line(
    recipe: Recipe, tmp_path: Path
) -> None:
    result = _merge(recipe, tmp_path, **{"rev-b": [provider_error("quota")]})
    assert [f.title for f in result.findings] == ["a1", "a-note"]
    assert result.verdict is Verdict.FAIL
    assert result.recipe is not None
    assert INCOMPLETE_FAIL_NOTE in result.recipe.stage_section
    assert "- Failed stage review rev-b: quota" in result.recipe.stage_section


def test_all_reviewers_failed_is_unknown(recipe: Recipe, tmp_path: Path) -> None:
    result = _merge(recipe, tmp_path, **{"rev-a": [provider_error()], "rev-b": [provider_error()]})
    assert result.verdict is Verdict.UNKNOWN and result.findings == []


def test_not_combed_mark(recipe: Recipe, tmp_path: Path) -> None:
    result = _merge(recipe, tmp_path, **{"comb-1": [provider_error(), comb(("F1", "KEEP"))]})
    marked = [f for f in result.findings if "not combed: comb-1 failed" in f.description]
    # Both passed through the failed comb-1; comb-2 kept F1 and left F2 undecided (kept).
    assert [f.title for f in marked] == ["a1", "a2-dropped"]
    assert result.verdict is Verdict.FAIL


def test_sums_and_no_dropped_finding_anywhere(recipe: Recipe, tmp_path: Path) -> None:
    result = _merge(recipe, tmp_path)
    assert result.cost_usd is not None
    assert round(result.cost_usd, 6) == round(0.01 * 2 + 0.002 * 4, 6)
    assert result.duration_seconds == 12.0 and result.turns == 6 and result.tool_calls_made == 18
    assert "a2-dropped" not in result.raw_output
    assert all("a2-dropped" not in f.title for f in result.findings)
    assert result.recipe is not None
    assert result.raw_output.count(RECIPE_SECTION_HEADING) == 1
    assert len(result.recipe.stage_section.splitlines()) > 6


def test_to_dict_keys_match_a_single_model_result(recipe: Recipe, tmp_path: Path) -> None:
    result = _merge(recipe, tmp_path)
    single = review_result([A1])
    assert set(result.to_dict()) == set(single.to_dict())


CORRECT = ReviewCategory.CORRECTNESS.value
TEST_DEBT = ReviewCategory.TEST_DEBT.value


@pytest.fixture
def filtered(recipe_aliases: object) -> Recipe:
    """Two reviewers, no combs; only ``correctness`` gates."""
    return Recipe(
        name="filtered", reviewers=("rev-a", "rev-b"), keep_categories=(ReviewCategory.CORRECTNESS,)
    )


def _filtered_merge(
    recipe: Recipe, tmp_path: Path, a: list[ReviewFinding], b: list[ReviewFinding]
) -> ReviewResult:
    script: dict[str, list[Scripted]] = {
        "rev-a": [review_result(a)],
        "rev-b": [review_result(b, Verdict.CONCERNS)],
    }
    outcome = run_scripted(recipe, ScriptedReviewCall(script), tmp_path)
    return merge_recipe(outcome, recipe.name, "code", {"diff": "HEAD~1"})


def _not_gating_rows(result: ReviewResult) -> list[str]:
    assert result.recipe is not None
    lines = result.recipe.stage_section.splitlines()
    start = lines.index(NOT_GATING_HEADING) + 4  # heading, blank, header row, rule row
    return [line for line in lines[start:] if line.startswith("|")]


def test_filter_splits_findings_and_the_not_gating_table(filtered: Recipe, tmp_path: Path) -> None:
    result = _filtered_merge(
        filtered,
        tmp_path,
        [
            review_finding("a-gate", Severity.CONCERN, CORRECT),
            review_finding("a-debt", Severity.CONCERN, TEST_DEBT),
            review_finding("a-note", Severity.NOTE, TEST_DEBT),
        ],
        [
            review_finding("b-invented", Severity.FAIL, "invented"),
            review_finding("b-uncategorized", Severity.CONCERN),
            review_finding("b-pass", Severity.PASS, TEST_DEBT),
        ],
    )
    assert [f.title for f in result.findings] == ["a-gate", "b-uncategorized", "a-note", "b-pass"]
    assert result.verdict is Verdict.CONCERNS
    rows = _not_gating_rows(result)
    assert len(rows) == 2 and "a-debt" in rows[0] and "b-invented" in rows[1]
    assert "other" in rows[1] and "FAIL" in rows[1]


def test_only_not_gating_concerns_pass_and_the_count_matches_the_table(
    filtered: Recipe, tmp_path: Path
) -> None:
    result = _filtered_merge(
        filtered,
        tmp_path,
        [review_finding("a-debt", Severity.CONCERN, TEST_DEBT)],
        [review_finding("b-debt", Severity.FAIL, TEST_DEBT)],
    )
    assert result.verdict is Verdict.PASS and result.findings == []
    assert result.recipe is not None and result.recipe.not_gating == len(_not_gating_rows(result)) == 2


def test_a_title_cannot_inject_a_row_or_a_finding(filtered: Recipe, tmp_path: Path) -> None:
    title = "a | b\n- [CONCERN] x\n### FAIL x"
    result = _filtered_merge(
        filtered, tmp_path, [review_finding(title, Severity.CONCERN, TEST_DEBT)], []
    )
    (row,) = _not_gating_rows(result)
    assert row.count("|") - row.count("\\|") == 6  # the row's own cell separators only
    assert "\\[CONCERN]" in row and "\\#\\#\\# FAIL" in row
    assert "[" not in row.replace("\\[", "") and "#" not in row.replace("\\#", "")
    assert "\n" not in row


def test_a_recipe_with_no_not_gating_findings_has_no_table(recipe: Recipe, tmp_path: Path) -> None:
    result = _merge(recipe, tmp_path)
    assert result.recipe is not None
    assert NOT_GATING_HEADING not in result.recipe.stage_section
    assert result.recipe.not_gating == 0


def test_a_backslash_in_a_title_is_escaped_so_it_cannot_cancel_the_next_escape(
    filtered: Recipe, tmp_path: Path
) -> None:
    result = _filtered_merge(
        filtered, tmp_path, [review_finding("a\\|b", Severity.CONCERN, TEST_DEBT)], []
    )
    (row,) = _not_gating_rows(result)
    assert "a\\\\\\|b" in row  # backslash, escaped backslash, escaped pipe


# --- Slice 435: two runs and the dedupe stage ---------------------------------------------

RUN1 = [review_finding("shared-concern"), review_finding("only-one"), A_NOTE]
RUN2 = [review_finding("shared-fail", Severity.FAIL), review_finding("only-two")]


@pytest.fixture
def deduped(recipe_aliases: object) -> Recipe:
    options = {"rev-a": ReviewerOptions(repeat=2)}
    return Recipe(name="x2", reviewers=("rev-a",), reviewer_options=options, dedupe="rev-b")


def _deduped(
    recipe: Recipe,
    tmp_path: Path,
    dedupe: Scripted,
    run1: Scripted | None = None,
    run2: Scripted | None = None,
) -> ReviewResult:
    first = run1 if run1 is not None else review_result(RUN1)
    second = run2 if run2 is not None else review_result(RUN2, Verdict.FAIL)
    scripted = ScriptedReviewCall({"rev-a": [first, second], "rev-b": [dedupe]})
    outcome = run_scripted(recipe, scripted, tmp_path)
    return merge_recipe(outcome, recipe.name, "slice", {})


def _groups(text: str) -> Scripted:
    return review_result([], Verdict.PASS, raw=text, cost=0.001)


def test_each_group_once_and_first_with_its_other_write_up(deduped: Recipe, tmp_path: Path) -> None:
    result = _deduped(deduped, tmp_path, _groups('{"groups": [["A1", "B1"]]}'))

    assert [f.title for f in result.findings] == ["shared-fail", "only-one", "only-two", "a-note"]
    merged = result.findings[0]
    assert merged.description == (
        "shared-fail detail\n\nReviewer: rev-a, run 2\n\n"
        'Also raised in run 1: "shared-concern" (src/app.py:3)\n\nshared-concern detail'
    )
    assert result.findings[1].description.endswith("Reviewer: rev-a, run 1")
    rows = [
        line for line in result.raw_output.splitlines() if line.startswith(("| review", "| dedupe"))
    ]
    assert len(rows) == 3
    assert rows[2].startswith("| dedupe rev-b | dedupe | rev-b |")
    assert "4 → 3 findings" in rows[2] and "$0.0010" in rows[2]


def test_two_reviewers_findings_merge_and_the_agreed_one_is_first(
    recipe_aliases: object, tmp_path: Path
) -> None:
    recipe = Recipe(name="pair", reviewers=("rev-a", "rev-b"), dedupe="comb-1")
    scripted = ScriptedReviewCall(
        {
            "rev-a": [review_result([review_finding("only-a", Severity.FAIL), review_finding("deep")])],
            "rev-b": [review_result([review_finding("quick"), review_finding("only-b")])],
            "comb-1": [_groups('{"groups": [["A2", "B1"]]}')],
        }
    )
    result = merge_recipe(run_scripted(recipe, scripted, tmp_path), recipe.name, "code", {})

    assert [f.title for f in result.findings] == ["deep", "only-a", "only-b"]
    assert result.findings[0].description == (
        'deep detail\n\nReviewer: rev-a\n\nAlso raised by rev-b: "quick" (src/app.py:3)\n\nquick detail'
    )
    assert "4 → 3 findings" in result.raw_output
    assert result.recipe is not None
    assert result.recipe.finding_reviewers == (("rev-a", "rev-b"), ("rev-a",), ("rev-b",))


def test_a_repeated_reviewers_runs_give_one_alias(deduped: Recipe, tmp_path: Path) -> None:
    result = _deduped(deduped, tmp_path, _groups('{"groups": [["A1", "B1"]]}'))

    assert result.recipe is not None
    # The merged pair, run 1's own, run 2's own, the note: one alias each, never twice.
    assert result.recipe.finding_reviewers == (("rev-a",),) * len(result.findings)


def test_the_merged_verdict_equals_the_unmerged_verdict(deduped: Recipe, tmp_path: Path) -> None:
    from squadron.review.parsers import verdict_from_findings

    result = _deduped(deduped, tmp_path, _groups('{"groups": [["A1", "B1"]]}'))
    assert result.verdict is verdict_from_findings([*RUN1, *RUN2])


def test_a_failed_dedupe_lists_every_finding_and_the_failure(deduped: Recipe, tmp_path: Path) -> None:
    result = _deduped(deduped, tmp_path, _groups("no json"))
    assert [f.title for f in result.findings] == [
        "shared-concern", "only-one", "shared-fail", "only-two", "a-note",
    ]  # fmt: skip
    assert "not merged" in result.raw_output
    assert "- Failed stage dedupe rev-b: the reply holds no JSON object" in result.raw_output
    assert result.recipe is not None and result.recipe.complete


def test_a_pass_review_stays_pass_when_dedupe_fails(deduped: Recipe, tmp_path: Path) -> None:
    passing = review_result([A_NOTE, review_finding("pass-1", Severity.PASS)], Verdict.PASS)
    passing_two = review_result([review_finding("pass-2", Severity.PASS)], Verdict.PASS)
    result = _deduped(deduped, tmp_path, provider_error(), run1=passing, run2=passing_two)
    assert result.verdict is Verdict.PASS


def test_one_failed_run_gives_the_other_runs_findings_complete(deduped: Recipe, tmp_path: Path) -> None:
    result = _deduped(deduped, tmp_path, _groups("unused"), run2=provider_error("quota"))
    assert [f.title for f in result.findings] == ["shared-concern", "only-one", "a-note"]
    assert result.recipe is not None and result.recipe.complete
    assert "| review rev-a, 2 of 2 | review | rev-a | — | harness_failure |" in result.raw_output


def test_both_runs_failed_is_incomplete(deduped: Recipe, tmp_path: Path) -> None:
    result = _deduped(
        deduped, tmp_path, _groups("unused"), run1=provider_error(), run2=provider_error()
    )
    assert result.recipe is not None and not result.recipe.complete
    assert result.verdict is Verdict.UNKNOWN
    assert INCOMPLETE_UNKNOWN_NOTE in result.raw_output


def test_a_dedupe_that_made_no_call_says_so(deduped: Recipe, tmp_path: Path) -> None:
    from squadron.recipes.recipe_merge import DEDUPE_NO_CALL

    result = _deduped(deduped, tmp_path, _groups("unused"), run2=provider_error())
    (row,) = [line for line in result.raw_output.splitlines() if line.startswith("| dedupe")]
    assert f"| ok | {DEDUPE_NO_CALL} | — |" in row


# --- Slice 953: the shipped recipe's section is pinned --------------------------------------

LINE_PASS_SECTION = """## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | vendor/x | ok | 3 findings | $0.0100 |
| review haiku | review | haiku | vendor/x | ok | 1 findings | $0.0100 |
| dedupe haiku | dedupe | haiku | vendor/x | ok | 3 → 2 findings | $0.0010 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | test-debt | CONCERN | src/app.py:3 | debt |"""


def test_the_shipped_line_pass_section_is_unchanged(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(aliases, "load_user_aliases", lambda: {})
    recipe = load_recipe(shipped_recipes_dir() / "haiku-line-pass.yaml")
    deep = [
        review_finding("shared", Severity.CONCERN, CORRECT),
        review_finding("deep-only", Severity.CONCERN, CORRECT),
        review_finding("debt", Severity.CONCERN, TEST_DEBT),
    ]
    quick = [review_finding("shared-again", Severity.CONCERN, CORRECT)]
    script: dict[str, list[Scripted]] = {
        "haiku-xhigh": [review_result(deep)],
        "haiku": [review_result(quick), _groups('{"groups": [["A1", "B1"]]}')],
    }
    outcome = run_scripted(recipe, ScriptedReviewCall(script), tmp_path)

    result = merge_recipe(outcome, recipe.name, "code", {"diff": "HEAD~1"})

    assert result.recipe is not None
    assert result.recipe.stage_section == LINE_PASS_SECTION


# --- Slice 953: verify stages and disputed findings ----------------------------------------

KEEP = CombDecision(verdict=CombVerdict.KEEP)
DROP = CombDecision(verdict=CombVerdict.DROP)
UNDECIDED = CombDecision(verdict=CombVerdict.UNDECIDED)


def _verify(*verifiers: str, **fields: object) -> RecipeStageResult:
    return stage(StageKind.VERIFY, "rev-a", chain=verifiers, **fields)  # type: ignore[arg-type]


def _disputed(finding: RecallFinding, *reasons: tuple[str, str | None]) -> DisputedFinding:
    return DisputedFinding(finding, reasons or (("v1", "wrong"), ("v2", "not changed")))


def _verified_merge(
    *verify_stages: RecipeStageResult,
    disputed: tuple[DisputedFinding, ...] = (),
    kept: tuple[RecallFinding, ...] = (),
    not_gating: tuple[RecallFinding, ...] = (),
) -> ReviewResult:
    """Merge one reviewer's review stage plus *verify_stages*, built directly."""
    reviewer = ReviewerOutcome(
        reviewer="rev-a",
        kept=kept,
        uncombed=(),
        source={f.finding_id: review_finding(f.title) for f in kept},
        not_combed={},
        not_gating=not_gating,
        disputed=disputed,
    )
    stages = (stage(StageKind.REVIEW, "rev-a"), *verify_stages)
    outcome = RecipeOutcome(
        stages=stages,
        reviewers=(reviewer,),
        complete=RecipeProgress(stages=list(stages)).complete,
        planned=(),
    )
    return merge_recipe(outcome, "verified", "code", {"diff": "HEAD~1"})


def _lines(result: ReviewResult, prefix: str) -> list[str]:
    assert result.recipe is not None
    return [x for x in result.recipe.stage_section.splitlines() if x.startswith(prefix)]


def _table_rows(result: ReviewResult, last_column: str) -> list[str]:
    """The rows of the table under "Not gating" whose header ends in *last_column*."""
    assert result.recipe is not None
    lines = result.recipe.stage_section.splitlines()
    (header,) = [
        i
        for i, x in enumerate(lines)
        if x.startswith("| Reviewer |") and x.endswith(f"| {last_column} |")
    ]
    rows: list[str] = []
    for line in lines[header + 2 :]:
        if not line.startswith("|"):
            break
        rows.append(line)
    return rows


def test_a_verify_row_counts_confirmed_disputed_and_undecided() -> None:
    findings = tuple(recall_finding(i) for i in range(1, 5))
    result = _verified_merge(
        _verify(
            "v1",
            "v2",
            findings=findings,
            decisions={"F1": KEEP, "F2": DROP, "F3": DROP, "F4": UNDECIDED},
        )
    )

    (row,) = _lines(result, "| verify")
    assert row.startswith("| verify rev-a > v1 > v2 | verify | v2 |")
    assert "| confirmed 1 / disputed 2 / undecided 1 |" in row


def test_a_failed_verify_stage_says_not_verified_and_the_review_is_complete() -> None:
    findings = (recall_finding(1), recall_finding(2))
    result = _verified_merge(_verify("v1", findings=findings, outcome=StageOutcome.HARNESS_FAILURE))

    (row,) = _lines(result, "| verify")
    assert "| harness_failure | 2 not verified |" in row
    assert _lines(result, "- Failed stage") == ["- Failed stage verify rev-a > v1: it failed"]
    assert result.recipe is not None and result.recipe.complete


def test_a_disputed_finding_has_one_row_with_every_verifiers_reason() -> None:
    finding = recall_finding(1, category=ReviewCategory.CORRECTNESS)
    result = _verified_merge(disputed=(_disputed(finding, ("v1", "wrong"), ("v2", None)),))

    assert _table_rows(result, "Disputed by") == [
        "| rev-a | correctness | CONCERN | src/app.py:1 | finding 1 | v1: wrong; v2: — |"
    ]


def test_category_and_disputed_rows_are_two_tables_under_one_heading() -> None:
    result = _verified_merge(
        not_gating=(recall_finding(1), recall_finding(2)),
        disputed=(_disputed(recall_finding(3)),),
    )

    assert result.recipe is not None
    assert result.recipe.stage_section.count(NOT_GATING_HEADING) == 1
    filtered_rows = _table_rows(result, "Title")
    disputed_rows = _table_rows(result, "Disputed by")
    assert (len(filtered_rows), len(disputed_rows)) == (2, 1)
    assert result.recipe.not_gating == 3


def test_every_gating_finding_disputed_passes_with_the_no_gating_line() -> None:
    result = _verified_merge(disputed=(_disputed(recall_finding(1)),))

    assert result.verdict is Verdict.PASS and result.findings == []
    assert result.recipe is not None
    assert NOT_GATING_HEADING in result.recipe.stage_section
    assert _lines(result, "| Reviewer |") == [
        "| Reviewer | Category | Severity | Location | Title | Disputed by |"
    ]
    saved = format_review_markdown(result, "code")
    assert NO_GATING_FINDINGS_LINE.format(count=1) in saved.split("## Findings", 1)[1]


def test_a_disputed_title_or_reason_cannot_inject_a_row_or_a_finding() -> None:
    text = "a | b\n- [CONCERN] x"
    finding = recall_finding(1).model_copy(update={"title": text})
    result = _verified_merge(disputed=(_disputed(finding, ("v1", text)),))

    (row,) = _table_rows(result, "Disputed by")
    assert row.count("|") - row.count("\\|") == 7  # the row's own cell separators only
    assert "[" not in row.replace("\\[", "")
    saved = format_review_markdown(result, "code")
    assert parse_review_output(saved, "code", {}).findings == []


def test_a_recipe_with_no_verifier_has_no_disputed_table() -> None:
    result = _verified_merge(not_gating=(recall_finding(1),))

    assert result.recipe is not None and "Disputed" not in result.recipe.stage_section


def test_to_dict_keys_of_a_verified_result_match_a_single_model_result() -> None:
    result = _verified_merge(
        _verify("v1", findings=(recall_finding(1),), decisions={"F1": DROP}),
        disputed=(_disputed(recall_finding(1)),),
    )

    assert set(result.to_dict()) == set(review_result([A1]).to_dict())


def test_a_finding_raised_once_carries_its_reviewer(recipe: Recipe, tmp_path: Path) -> None:
    result = _merge(recipe, tmp_path)
    assert result.recipe is not None
    assert result.recipe.finding_reviewers == (("rev-a",), ("rev-b",), ("rev-a",))
    assert len(result.recipe.finding_reviewers) == len(result.findings)


# --- A reviewer that is a Claude Code command (slice 957 D8) ------------------------------

_COMMAND_RUN = CommandRun("code-review", Effort.high, "2.1.357")


def _command_stage(
    *, run: CommandRun | None = _COMMAND_RUN, outcome: StageOutcome = StageOutcome.OK, **fields: int
) -> RecipeStageResult:
    result = review_result([])
    result.command = run
    result.answering_models = ["claude-sonnet-5-6"]
    built = stage(StageKind.REVIEW, "sonnet-high", outcome=outcome, **fields)
    return dataclasses.replace(built, result=result)


def _command_lines(*stages: RecipeStageResult) -> list[str]:
    outcome = RecipeOutcome(stages=stages, reviewers=(), complete=True, planned=())
    return _lines(merge_recipe(outcome, "r", "code", {}), ">")


def test_a_finished_command_run_has_one_line() -> None:
    assert _command_lines(_command_stage(), _command_stage(run=None)) == [
        "> `sonnet-high` ran Claude Code's `/code-review` at high effort on claude-sonnet-5-6 "
        "(Claude Code 2.1.357)."
    ]


def test_a_repeated_command_reviewers_lines_name_the_run() -> None:
    lines = _command_lines(*(_command_stage(repeat=n, repeat_count=2) for n in (1, 2)))

    assert [line.split(" ran ")[0] for line in lines] == [
        "> `sonnet-high`, run 1,",
        "> `sonnet-high`, run 2,",
    ]


def test_a_failed_command_run_has_no_line() -> None:
    assert _command_lines(_command_stage(outcome=StageOutcome.CONFIG_FAILURE)) == []


def test_a_version_the_cli_did_not_report_is_said_to_be_missing() -> None:
    (line,) = _command_lines(_command_stage(run=CommandRun("code-review", Effort.high, None)))

    assert line.endswith("(Claude Code version not reported).")


# --- An effort asked for in this review (slice 958 D8) ------------------------------------


def _effort_merge(effort: Effort | None) -> ReviewResult:
    outcome = RecipeOutcome(
        stages=(stage(StageKind.REVIEW, "rev-a"),), reviewers=(), complete=True, planned=()
    )
    return merge_recipe(outcome, "r", "code", {}, reviewer_effort=effort)


def test_an_asked_effort_is_on_the_result_and_under_the_stage_table() -> None:
    result = _effort_merge(Effort.low)

    assert result.effort is Effort.low
    assert result.recipe is not None
    lines = result.recipe.stage_section.splitlines()
    assert lines[-1] == "Reviewer effort for this review: low."
    assert (lines[-2], lines[-3][:1]) == ("", "|")
    assert "effort: low" in format_review_markdown(result, "code").splitlines()


def test_without_an_asked_effort_the_review_names_none() -> None:
    result = _effort_merge(None)

    assert result.effort is None
    assert REVIEWER_EFFORT_LINE.split("{")[0] not in result.raw_output


def _undercovered(findings: list[ReviewFinding]) -> ReviewResult:
    """A reviewer's CONCERNS review that read too little of the diff."""
    result = review_result(findings)
    result.coverage_findings = [review_finding("read too little", category=COVERAGE_CATEGORY)]
    return result


@pytest.mark.parametrize(
    ("category", "gating", "kept_apart"),
    [(TEST_DEBT, ["read too little"], []), (CORRECT, ["a"], ["read too little"])],
    ids=["nothing else gates", "a finding gates"],
)
def test_an_undercovered_review_never_passes_on_the_filter_alone(
    filtered: Recipe, tmp_path: Path, category: str, gating: list[str], kept_apart: list[str]
) -> None:
    script: dict[str, list[Scripted]] = {
        "rev-a": [_undercovered([review_finding("a", Severity.CONCERN, category)])],
        "rev-b": [review_result([], Verdict.PASS)],
    }
    outcome = run_scripted(filtered, ScriptedReviewCall(script), tmp_path)

    result = merge_recipe(outcome, filtered.name, "code", {"diff": "HEAD~1"})

    assert result.verdict is Verdict.CONCERNS
    assert [f.title for f in result.findings] == gating
    assert [f.title for f in result.coverage_findings] == kept_apart
    assert result.recipe is not None
    assert result.recipe.finding_reviewers == (("rev-a",),)


def test_a_repeated_reviewers_coverage_findings_name_the_run(deduped: Recipe, tmp_path: Path) -> None:
    result = _deduped(
        deduped, tmp_path, _groups('{"groups": []}'), _undercovered(RUN1), _undercovered(RUN2)
    )

    assert [f.description.splitlines()[-1] for f in result.coverage_findings] == [
        "Reviewer: rev-a, run 1",
        "Reviewer: rev-a, run 2",
    ]
