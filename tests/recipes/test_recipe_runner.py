"""The recipe runner: stage order, kept findings, failures and the slow warning (434 D3-D5)."""

from __future__ import annotations

import asyncio
import logging
from pathlib import Path
from typing import Any

import pytest

from squadron.core.finding_categories import ReviewCategory
from squadron.core.models import Effort
from squadron.metrology.identity import template_behavior_hash
from squadron.metrology.recall_run_models import CombVerdict, StageKind, StageOutcome
from squadron.project_rules.render import RULES_SEPARATOR
from squadron.recipes.comb_call import COMB_ALLOWED_TOOLS, ReviewCall, call_comb
from squadron.recipes.dedupe import DedupeCall, call_dedupe
from squadron.recipes.recipe import Recipe, ReviewerOptions, load_recipe
from squadron.recipes.recipe_outcome import RecipeOutcome, RecipeProgress
from squadron.recipes.recipe_runner import RecipeReviewCall, run_recipe
from squadron.recipes.recipe_search import shipped_recipes_dir
from squadron.recipes.stage_config import builtin_template, plan_recipe, planned_stages
from squadron.review.models import ReviewResult, Severity, Verdict
from squadron.review.templates import ReviewTemplate
from tests.pipeline.actions.line_pass_support import line_pass_script, verified_script
from tests.recipes.conftest import RECIPE_ALIASES
from tests.recipes.support import (
    Scripted,
    ScriptedReviewCall,
    decisions_text,
    provider_error,
    provider_error_with_spend,
    review_finding,
    review_result,
    run_scripted,
)

LOGGER = "squadron.recipes.recipe_runner"
CHANGED = ["src/app.py", "src/util.py"]
INPUTS = {"cwd": ".", "diff": "HEAD~1"}

A1, A2 = review_finding("a1"), review_finding("a2")
A_NOTE = review_finding("a-note", Severity.NOTE)
B1 = review_finding("b1", Severity.FAIL)


def comb(*pairs: tuple[str, str]) -> Scripted:
    return review_result([], Verdict.PASS, raw=decisions_text(*pairs))


def _script(**overrides: list[Scripted]) -> dict[str, list[Scripted]]:
    script: dict[str, list[Scripted]] = {
        "rev-a": [review_result([A1, A2, A_NOTE])],
        "rev-b": [review_result([B1], Verdict.FAIL)],
        # call 0 is rev-a's chain, call 1 is rev-b's
        "comb-1": [comb(("F1", "KEEP"), ("F2", "DROP")), comb(("F1", "KEEP"))],
        "comb-2": [comb(("F1", "KEEP")), comb(("F1", "KEEP"))],
    }
    script.update(overrides)
    return script


def _run(
    recipe: Recipe,
    scripted: ReviewCall,
    tmp_path: Path,
    *,
    slow_after_s: float = 60,
    progress: RecipeProgress | None = None,
    dedupe_call: DedupeCall | None = None,
) -> RecipeOutcome:
    call = RecipeReviewCall(
        template=builtin_template("code"),
        inputs=INPUTS,
        options={"allowed_tools": ["read_file"], "rules_content": "rules"},
        review_call=scripted,
        comb_call=call_comb,
        dedupe_call=dedupe_call,
    )
    return asyncio.run(
        run_recipe(
            recipe,
            call=call,
            plan=plan_recipe(recipe, call.template),
            changed_files=CHANGED,
            cwd=tmp_path,
            slow_after_s=slow_after_s,
            progress=progress if progress is not None else RecipeProgress(),
        )
    )


def _warnings(caplog: pytest.LogCaptureFixture) -> list[str]:
    return [r.getMessage() for r in caplog.records if r.levelno == logging.WARNING and r.name == LOGGER]


def test_stage_order_and_call_inputs(recipe: Recipe, tmp_path: Path) -> None:
    scripted = ScriptedReviewCall(_script())
    outcome = _run(recipe, scripted, tmp_path)
    assert scripted.aliases() == ["rev-a", "comb-1", "comb-2", "rev-b", "comb-1", "comb-2"]
    for record in scripted.calls:
        if record.alias.startswith("comb"):
            assert record.template == "comb"
            assert record.allowed_tools == list(COMB_ALLOWED_TOOLS)
            assert record.inputs["changed_files"] == "\n".join(CHANGED)
            assert record.cwd == str(tmp_path)
        else:
            assert record.template == "code"
            assert record.inputs == INPUTS
            assert record.allowed_tools == ["read_file"]
    assert outcome.complete


def test_planned_and_kept_findings(recipe: Recipe, tmp_path: Path) -> None:
    outcome = _run(recipe, ScriptedReviewCall(_script()), tmp_path)
    template = builtin_template("code")
    assert list(outcome.planned) == planned_stages(recipe, template_behavior_hash(template))
    rev_a, rev_b = outcome.reviewers
    assert [f.title for f in rev_a.kept] == ["a1"]  # a2 dropped by comb-1
    assert [f.title for f in rev_a.uncombed] == ["a-note"]
    assert [f.title for f in rev_b.kept] == ["b1"]
    comb_1 = outcome.stages[1]
    assert comb_1.decisions["F2"].verdict is CombVerdict.DROP


def test_empty_comb_input_makes_no_call(recipe: Recipe, tmp_path: Path) -> None:
    script = _script(**{"rev-a": [review_result([A_NOTE], Verdict.PASS)]})
    scripted = ScriptedReviewCall(script)
    outcome = _run(recipe, scripted, tmp_path)
    assert scripted.aliases() == ["rev-a", "rev-b", "comb-1", "comb-2"]
    empty = [s for s in outcome.stages if s.reviewer == "rev-a" and s.kind is StageKind.COMB]
    assert [s.outcome for s in empty] == [StageOutcome.OK, StageOutcome.OK]
    assert all(s.result is None and not s.decisions for s in empty)


def test_effort_sent_is_the_results_effort_never_the_alias_config(
    recipe: Recipe, tmp_path: Path
) -> None:
    script = _script(**{"rev-b": [review_result([B1], Verdict.FAIL, effort=Effort.low)]})
    outcome = _run(recipe, ScriptedReviewCall(script), tmp_path)
    by_alias = {s.alias: s for s in outcome.stages if s.kind is StageKind.REVIEW}
    assert RECIPE_ALIASES["rev-a"].get("effort") is Effort.high  # configured, never sent here
    assert by_alias["rev-a"].effort_sent is None
    assert by_alias["rev-b"].effort_sent is Effort.low


# --- D5 failed stages -------------------------------------------------------------


def test_reviewer_provider_error_is_harness_failure_and_skips_its_combs(
    recipe: Recipe, tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    scripted = ScriptedReviewCall(_script(**{"rev-a": [provider_error("quota exceeded")]}))
    with caplog.at_level(logging.WARNING, logger=LOGGER):
        outcome = _run(recipe, scripted, tmp_path)
    assert scripted.aliases() == ["rev-a", "rev-b", "comb-1", "comb-2"]
    failed = outcome.stages[0]
    assert failed.outcome is StageOutcome.HARNESS_FAILURE and failed.reason == "quota exceeded"
    assert outcome.reviewers[0].kept == () and not outcome.complete
    assert any(
        "recipe duo" in w and "review rev-a" in w and "quota exceeded" in w for w in _warnings(caplog)
    )


def test_reviewer_unknown_verdict_is_config_failure_and_findings_unused(
    recipe: Recipe, tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    scripted = ScriptedReviewCall(_script(**{"rev-a": [review_result([A1], Verdict.UNKNOWN)]}))
    with caplog.at_level(logging.WARNING, logger=LOGGER):
        outcome = _run(recipe, scripted, tmp_path)
    assert outcome.stages[0].outcome is StageOutcome.CONFIG_FAILURE
    assert outcome.reviewers[0].kept == () and not outcome.complete
    assert "comb-1" not in scripted.aliases()[:2]
    assert any("review rev-a" in w and "UNKNOWN" in w for w in _warnings(caplog))


@pytest.mark.parametrize(
    ("first_comb", "outcome_kind"),
    [
        (provider_error("comb down"), StageOutcome.HARNESS_FAILURE),
        (comb(), StageOutcome.CONFIG_FAILURE),  # no parseable decision line
    ],
)
def test_failed_comb_passes_input_on_uncombed(
    recipe: Recipe,
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
    first_comb: Scripted,
    outcome_kind: StageOutcome,
) -> None:
    script = _script(**{"comb-1": [first_comb, comb(("F1", "KEEP"))]})
    scripted = ScriptedReviewCall(script)
    with caplog.at_level(logging.WARNING, logger=LOGGER):
        outcome = _run(recipe, scripted, tmp_path)
    failed = outcome.stages[1]
    assert failed.outcome is outcome_kind and failed.not_combed == ("F1", "F2")
    second = scripted.calls[2]
    assert second.alias == "comb-2" and "F2" in second.inputs["findings"]  # both passed on
    rev_a = outcome.reviewers[0]
    assert rev_a.not_combed == {"F1": "comb-1", "F2": "comb-1"}
    assert not outcome.complete
    assert any("comb rev-a > comb-1" in w for w in _warnings(caplog))


def test_partial_decisions_are_undecided_and_kept(recipe: Recipe, tmp_path: Path) -> None:
    script = _script(**{"comb-1": [comb(("F1", "DROP")), comb(("F1", "KEEP"))]})
    scripted = ScriptedReviewCall(script)
    outcome = _run(recipe, scripted, tmp_path)
    comb_1 = outcome.stages[1]
    assert comb_1.outcome is StageOutcome.OK
    assert comb_1.decisions["F2"].verdict is CombVerdict.UNDECIDED
    assert [f.title for f in outcome.reviewers[0].kept] == ["a2"]
    assert scripted.aliases()[2] == "rev-b"  # nothing left for comb-2 on rev-a's chain
    assert outcome.complete


def test_repeated_and_unknown_ids_warn_with_both_counts(
    recipe: Recipe, tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    noisy = comb(("F1", "KEEP"), ("F1", "DROP"), ("F2", "DROP"), ("F9", "KEEP"))
    script = _script(**{"comb-1": [noisy, comb(("F1", "KEEP"))]})
    with caplog.at_level(logging.WARNING, logger=LOGGER):
        outcome = _run(recipe, ScriptedReviewCall(script), tmp_path)
    comb_1 = outcome.stages[1]
    assert comb_1.outcome is StageOutcome.OK
    assert (comb_1.duplicate_decisions, comb_1.unknown_ids) == (1, 1)
    assert comb_1.decisions["F1"].verdict is CombVerdict.KEEP  # first decision wins
    assert any("repeated 1 decision(s)" in w and "1 unknown id(s)" in w for w in _warnings(caplog))


def test_unexpected_exception_propagates_with_finished_stages_in_progress(
    recipe: Recipe, tmp_path: Path
) -> None:
    progress = RecipeProgress()
    scripted = ScriptedReviewCall(_script(**{"rev-b": [RuntimeError("parse bug")]}))
    with pytest.raises(RuntimeError, match="parse bug"):
        _run(recipe, scripted, tmp_path, progress=progress)
    assert [s.alias for s in progress.stages] == ["rev-a", "comb-1", "comb-2"]


def test_reviewer_chains_run_at_once_and_record_in_recipe_order(recipe: Recipe, tmp_path: Path) -> None:
    # #372: each review waits until both have started, so a serial run times out here.
    # rev-a then lags, so rev-b's chain finishes first; the stages still read in recipe order.
    scripted = ScriptedReviewCall(_script())
    both_started = asyncio.Barrier(2)

    async def gated(template: ReviewTemplate, inputs: dict[str, str], **kwargs: Any) -> ReviewResult:
        alias = kwargs["alias"]
        if alias in ("rev-a", "rev-b"):
            await asyncio.wait_for(both_started.wait(), timeout=2)
        if alias == "rev-a":
            await asyncio.sleep(0.05)
        return await scripted(template, inputs, **kwargs)

    outcome = _run(recipe, gated, tmp_path)

    assert scripted.aliases()[-3:] == ["rev-a", "comb-1", "comb-2"]
    assert [(s.kind, s.reviewer) for s in outcome.stages] == [
        (StageKind.REVIEW, "rev-a"),
        (StageKind.COMB, "rev-a"),
        (StageKind.COMB, "rev-a"),
        (StageKind.REVIEW, "rev-b"),
        (StageKind.COMB, "rev-b"),
        (StageKind.COMB, "rev-b"),
    ]
    assert [r.reviewer for r in outcome.reviewers] == ["rev-a", "rev-b"]
    assert outcome.complete


def test_slow_stage_logs_one_warning_and_finishes(
    recipe: Recipe, tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    single = Recipe(name="solo", reviewers=("rev-a",))
    scripted = ScriptedReviewCall(_script(), delay_s=0.2)
    with caplog.at_level(logging.WARNING, logger=LOGGER):
        outcome = _run(single, scripted, tmp_path, slow_after_s=0.05)
    (warning,) = _warnings(caplog)
    assert "recipe solo" in warning and "review rev-a" in warning and "still running after" in warning
    assert outcome.complete and len(outcome.stages) == 1


def test_failed_stage_keeps_the_spend_its_error_reported(recipe: Recipe, tmp_path: Path) -> None:
    script = _script(**{"rev-a": [provider_error_with_spend(cost=0.03, prompt_tokens=500)]})
    outcome = _run(recipe, ScriptedReviewCall(script), tmp_path)
    failed = outcome.stages[0]
    assert failed.outcome is StageOutcome.HARNESS_FAILURE and failed.made_call
    assert (failed.usage.cost_usd, failed.usage.turns, failed.usage.duration_s) == (0.03, 2, 4.0)
    assert failed.tokens.prompt == 500


def test_failed_stage_that_reported_nothing_spent_nothing(recipe: Recipe, tmp_path: Path) -> None:
    outcome = _run(recipe, ScriptedReviewCall(_script(**{"rev-a": [provider_error()]})), tmp_path)
    assert not outcome.stages[0].made_call


LINE_PASS_RULES = "read every changed line"
CORRECT = ReviewCategory.CORRECTNESS.value
TEST_DEBT = ReviewCategory.TEST_DEBT.value


def _options_recipe() -> Recipe:
    """rev-b is a no-tools line pass with its own rules; only correctness gates."""
    line_pass = ReviewerOptions(tools=False, rules="line.md").model_copy(
        update={"rules_content": LINE_PASS_RULES}
    )
    return Recipe(
        name="line",
        reviewers=("rev-a", "rev-b"),
        reviewer_options={"rev-b": line_pass},
        keep_categories=(ReviewCategory.CORRECTNESS,),
    )


def _filter_script(**overrides: list[Scripted]) -> dict[str, list[Scripted]]:
    script: dict[str, list[Scripted]] = {
        "rev-a": [
            review_result(
                [
                    review_finding("a-gate", Severity.CONCERN, CORRECT),
                    review_finding("a-debt", Severity.CONCERN, TEST_DEBT),
                    review_finding("a-note", Severity.NOTE, TEST_DEBT),
                ]
            )
        ],
        "rev-b": [
            review_result(
                [
                    review_finding("b-gate", Severity.FAIL, CORRECT),
                    review_finding("b-invented", Severity.FAIL, "made-up-category"),
                    review_finding("b-uncategorized", Severity.CONCERN),
                ],
                Verdict.FAIL,
            )
        ],
    }
    script.update(overrides)
    return script


@pytest.mark.usefixtures("recipe_aliases")
def test_reviewer_with_options_gets_its_own_call_options(tmp_path: Path) -> None:
    scripted = ScriptedReviewCall(_filter_script())
    _run(_options_recipe(), scripted, tmp_path)
    first, second = scripted.calls
    assert (first.alias, first.no_tools, first.rules_content) == ("rev-a", None, "rules")
    assert second.alias == "rev-b"
    assert second.no_tools is True
    assert second.rules_content == f"rules{RULES_SEPARATOR}{LINE_PASS_RULES}"


@pytest.mark.usefixtures("recipe_aliases")
def test_kept_and_not_gating_partition_the_concern_and_fail_findings(tmp_path: Path) -> None:
    outcome = _run(_options_recipe(), ScriptedReviewCall(_filter_script()), tmp_path)
    rev_a, rev_b = outcome.reviewers
    assert [f.title for f in rev_a.kept] == ["a-gate"]
    assert [f.title for f in rev_a.not_gating] == ["a-debt"]
    assert [f.title for f in rev_a.uncombed] == ["a-note"]  # NOTE is never filtered
    assert [f.title for f in rev_b.kept] == ["b-gate", "b-uncategorized"]
    assert [f.title for f in rev_b.not_gating] == ["b-invented"]
    assert set(rev_b.source) == {"F1", "F2", "F3"}  # the id map still covers every finding


@pytest.mark.usefixtures("recipe_aliases")
def test_failed_line_pass_warns_and_makes_the_recipe_incomplete(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.WARNING, logger=LOGGER)
    scripted = ScriptedReviewCall(_filter_script(**{"rev-b": [provider_error("line pass down")]}))
    outcome = _run(_options_recipe(), scripted, tmp_path)
    failed = outcome.stages[1]
    assert (failed.reviewer, failed.outcome) == ("rev-b", StageOutcome.HARNESS_FAILURE)
    assert not outcome.complete
    assert outcome.reviewers[1].kept == ()
    warnings = _warnings(caplog)
    assert len(warnings) == 1 and "rev-b" in warnings[0]


@pytest.mark.usefixtures("recipe_aliases")
def test_recipe_with_no_options_and_no_filter_calls_with_the_step_options(
    recipe: Recipe, tmp_path: Path
) -> None:
    scripted = ScriptedReviewCall(_script())
    outcome = _run(recipe, scripted, tmp_path)
    reviews = [c for c in scripted.calls if not c.alias.startswith("comb")]
    assert all(c.no_tools is None and c.rules_content == "rules" for c in reviews)
    assert all(r.not_gating == () for r in outcome.reviewers)


def test_scripted_review_call_rejects_a_keyword_the_real_call_does_not_take() -> None:
    scripted = ScriptedReviewCall({"rev-a": [review_result([])]})
    with pytest.raises(TypeError, match="unexpected keyword"):
        asyncio.run(
            scripted(builtin_template("code"), {}, profile="p", alias="rev-a", no_such_option=1)
        )


# --- Slice 435: repeats and the dedupe stage ----------------------------------------------


@pytest.fixture
def repeated(recipe_aliases: object) -> Recipe:
    return Recipe(
        name="x2", reviewers=("rev-a",), reviewer_options={"rev-a": ReviewerOptions(repeat=2)}
    )


def test_repeat_without_dedupe_runs_each_repeat_as_its_own_stage(
    repeated: Recipe, tmp_path: Path
) -> None:
    from squadron.recipes.recipe_merge import merge_recipe

    first = review_result([A1], raw="run one")
    second = review_result([A2, review_finding("a3")], raw="run two", cost=0.02)
    scripted = ScriptedReviewCall({"rev-a": [first, second]})

    outcome = _run(repeated, scripted, tmp_path)

    assert [s.label for s in outcome.stages] == ["review rev-a, 1 of 2", "review rev-a, 2 of 2"]
    assert scripted.aliases() == ["rev-a", "rev-a"]
    one, two = outcome.stages
    assert [f.title for f in one.findings] == ["a1"] and one.raw_output == "run one"
    assert [f.title for f in two.findings] == ["a2", "a3"] and two.raw_output == "run two"
    assert (one.usage.cost_usd, two.usage.cost_usd) == (0.01, 0.02)
    assert [(r.repeat, r.repeat_count) for r in outcome.reviewers] == [(1, 2), (2, 2)]
    merged = merge_recipe(outcome, "x2", "code", {})
    assert [f.title for f in merged.findings] == ["a1", "a2", "a3"]


def test_a_failed_repeat_is_logged_and_the_review_stays_complete(
    repeated: Recipe, tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    scripted = ScriptedReviewCall({"rev-a": [provider_error("quota exceeded"), review_result([A1])]})
    with caplog.at_level(logging.WARNING, logger=LOGGER):
        outcome = _run(repeated, scripted, tmp_path)
    assert [s.outcome for s in outcome.stages] == [StageOutcome.HARNESS_FAILURE, StageOutcome.OK]
    assert outcome.complete
    assert any("review rev-a, 1 of 2" in w and "quota exceeded" in w for w in _warnings(caplog))


DEDUPE_ALIAS = "rev-b"


@pytest.fixture
def deduped(repeated: Recipe) -> Recipe:
    return repeated.model_copy(update={"dedupe": DEDUPE_ALIAS})


def _groups(text: str) -> Scripted:
    return review_result([], Verdict.PASS, raw=text)


def _dedupe_script(dedupe: Scripted, *, second: Scripted | None = None) -> ScriptedReviewCall:
    run_two = second if second is not None else review_result([review_finding("a1-again"), A2])
    return ScriptedReviewCall({"rev-a": [review_result([A1, A_NOTE]), run_two], DEDUPE_ALIAS: [dedupe]})


def test_dedupe_stage_runs_last_on_labeled_gating_findings(deduped: Recipe, tmp_path: Path) -> None:
    scripted = _dedupe_script(_groups('{"groups": [["A1", "B1"]]}'))

    outcome = _run(deduped, scripted, tmp_path, dedupe_call=call_dedupe)

    assert [s.label for s in outcome.stages] == [
        "review rev-a, 1 of 2",
        "review rev-a, 2 of 2",
        f"dedupe {DEDUPE_ALIAS}",
    ]
    sent = scripted.calls[-1]
    assert sent.template == "dedupe" and sent.no_tools is True
    findings = sent.inputs["findings"]
    assert "A1 [CONCERN] a1" in findings and "B1 [CONCERN] a1-again" in findings
    assert "B2 [CONCERN] a2" in findings and "a-note" not in findings
    dedupe = outcome.stages[-1]
    assert dedupe.outcome is StageOutcome.OK
    assert [f.finding_id for f in dedupe.findings] == ["A1", "B1", "B2"]
    assert [[(m.repeat, m.finding_id) for m in g] for g in dedupe.groups] == [[(1, "F1"), (2, "F1")]]


def test_a_merged_recipe_result_keeps_the_conflict_tag(deduped: Recipe, tmp_path: Path) -> None:
    """Slice 438: a tagged FAIL finding keeps its tag through the recipe and its dedupe."""
    from squadron.recipes.recipe_merge import merge_recipe

    tagged = review_finding("cost cap", Severity.FAIL)
    tagged.conflicts_with = "docs/arch.md"
    scripted = ScriptedReviewCall(
        {
            "rev-a": [
                review_result([review_finding("cost", Severity.FAIL)], Verdict.FAIL),
                review_result([tagged], Verdict.FAIL),
            ],
            DEDUPE_ALIAS: [_groups('{"groups": [["A1", "B1"]]}')],
        }
    )

    outcome = _run(deduped, scripted, tmp_path, dedupe_call=call_dedupe)
    merged = merge_recipe(outcome, "x2", "code", {})

    assert [(f.title, f.conflicts_with) for f in merged.findings] == [("cost", "docs/arch.md")]


@pytest.mark.parametrize(
    "answer",
    [
        provider_error("dedupe quota"),
        _groups("no json"),
        _groups('{"groups": [["A1", "B1"]'),
        _groups('{"pairs": []}'),
        _groups('{"groups": [["A1", "B9"]]}'),
        _groups('{"groups": [["A1", "B1"], ["A1", "B2"]]}'),
        _groups('{"groups": [["A1"]]}'),
        _groups('{"groups": [["B1", "B2"]]}'),
    ],
    ids=[
        "provider error",
        "no json",
        "unparsable",
        "no groups key",
        "unknown label",
        "label twice",
        "group of one",
        "one run only",
    ],
)
def test_a_failed_dedupe_passes_findings_through(
    deduped: Recipe, tmp_path: Path, caplog: pytest.LogCaptureFixture, answer: Scripted
) -> None:
    scripted = _dedupe_script(answer)
    with caplog.at_level(logging.WARNING, logger=LOGGER):
        outcome = _run(deduped, scripted, tmp_path, dedupe_call=call_dedupe)
    dedupe = outcome.stages[-1]
    assert dedupe.kind is StageKind.DEDUPE and dedupe.outcome is not StageOutcome.OK
    assert dedupe.reason and dedupe.groups == ()
    assert any(f"dedupe {DEDUPE_ALIAS}" in w for w in _warnings(caplog))
    assert [len(r.kept) for r in outcome.reviewers] == [1, 2]
    assert outcome.complete


def test_no_dedupe_call_when_one_repeat_failed(deduped: Recipe, tmp_path: Path) -> None:
    scripted = _dedupe_script(_groups("unused"), second=provider_error())
    outcome = _run(deduped, scripted, tmp_path, dedupe_call=call_dedupe)
    assert DEDUPE_ALIAS not in scripted.aliases()
    dedupe = outcome.stages[-1]
    assert (dedupe.outcome, dedupe.groups, dedupe.made_call) == (StageOutcome.OK, (), False)
    assert outcome.complete


def test_no_dedupe_call_when_one_run_has_no_gating_finding(deduped: Recipe, tmp_path: Path) -> None:
    scripted = _dedupe_script(_groups("unused"), second=review_result([A_NOTE]))
    scripted.script["rev-a"][0] = review_result([A1, A2])
    outcome = _run(deduped, scripted, tmp_path, dedupe_call=call_dedupe)
    assert DEDUPE_ALIAS not in scripted.aliases()
    assert outcome.stages[-1].outcome is StageOutcome.OK


def test_no_dedupe_call_and_incomplete_when_one_of_two_reviewers_failed(
    recipe_aliases: object, tmp_path: Path
) -> None:
    recipe = Recipe(name="pair", reviewers=("rev-a", "rev-b"), dedupe="comb-1")
    scripted = ScriptedReviewCall(
        {"rev-a": [review_result([A1, A2])], "rev-b": [provider_error()], "comb-1": [_groups("unused")]}
    )
    outcome = _run(recipe, scripted, tmp_path, dedupe_call=call_dedupe)
    assert "comb-1" not in scripted.aliases()
    assert not outcome.complete


def test_a_dedupe_recipe_without_a_dedupe_call_raises_before_any_call(
    deduped: Recipe, tmp_path: Path
) -> None:
    scripted = _dedupe_script(_groups("unused"))
    with pytest.raises(ValueError, match="dedupe"):
        _run(deduped, scripted, tmp_path)
    assert scripted.calls == []


# --- An effort asked for in this review goes to the reviewers only (slice 958 D5) -----------


def _efforts(name: str, script: dict[str, list[Scripted]], cwd: Path) -> list[tuple[str, str | None]]:
    """(alias, effort) of every call a shipped recipe makes at ``low``."""
    recipe = load_recipe(shipped_recipes_dir() / f"{name}.yaml")
    scripted = ScriptedReviewCall(script)
    outcome = run_scripted(recipe, scripted, cwd, reviewer_effort=Effort.low)
    assert outcome.complete
    return sorted((c.alias, c.effort) for c in scripted.calls)


def test_the_dedupe_call_on_a_reviewers_alias_keeps_that_alias_level(tmp_path: Path) -> None:
    """``haiku`` is a reviewer and the dedupe model of ``haiku-line-pass``."""
    recipe = load_recipe(shipped_recipes_dir() / "haiku-line-pass.yaml")
    scripted = ScriptedReviewCall(line_pass_script())

    run_scripted(recipe, scripted, tmp_path, reviewer_effort=Effort.low)

    assert [(c.alias, c.template, c.effort) for c in scripted.calls] == [
        ("haiku-xhigh", "code", Effort.low),
        ("haiku", "code", Effort.low),
        ("haiku", "dedupe", None),
    ]


def test_combs_keep_their_alias_level(tmp_path: Path) -> None:
    keep = [comb(("F1", "KEEP"))]
    script = {"haiku-xhigh": [review_result([A1])], "sol": [review_result([B1])], "luna-r": keep}

    assert _efforts("haiku-sol-luna", script, tmp_path) == [
        ("haiku-xhigh", Effort.low),
        ("luna-r", None),
        ("luna-r", None),
        ("sol", Effort.low),
    ]


def test_verifiers_keep_their_alias_level(tmp_path: Path) -> None:
    assert _efforts("haiku-line-pass-verified", verified_script(), tmp_path) == [
        ("haiku", Effort.low),
        ("haiku-xhigh", Effort.low),
        ("opus-high", Effort.high),
        ("sol-r", None),
    ]


def test_without_an_asked_effort_each_reviewer_keeps_its_own(recipe: Recipe, tmp_path: Path) -> None:
    scripted = ScriptedReviewCall(_script())
    run_scripted(recipe, scripted, tmp_path)
    assert {c.alias: c.effort for c in scripted.calls if c.alias.startswith("rev")} == {
        "rev-a": Effort.high,
        "rev-b": None,
    }
