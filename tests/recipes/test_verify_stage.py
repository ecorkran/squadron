"""The verify stages of a recipe run (slice 953, D2, D3, D5). No model is called."""

from __future__ import annotations

import logging
from pathlib import Path

import pytest

from squadron.core.finding_categories import ReviewCategory
from squadron.metrology.recall_run_models import StageKind, StageOutcome, StageUsage
from squadron.models import aliases
from squadron.models.aliases import ModelAlias
from squadron.recipes.recipe import Recipe
from squadron.recipes.recipe_merge import merge_recipe
from squadron.recipes.recipe_outcome import RecipeOutcome, RecipeProgress, RecipeStageResult
from squadron.review.models import Severity, Verdict
from tests.recipes.support import (
    Scripted,
    ScriptedReviewCall,
    provider_error,
    review_finding,
    review_result,
    run_scripted,
)

CORRECT = ReviewCategory.CORRECTNESS.value
#: The verifiers are the fixture's comb aliases; ``dedup`` groups the reviewers' findings.
FIRST, SECOND, DEDUPER = "comb-1", "comb-2", "dedup"


@pytest.fixture
def dedupe_alias(monkeypatch: pytest.MonkeyPatch, recipe_aliases: dict[str, ModelAlias]) -> None:
    registry: dict[str, ModelAlias] = {
        **recipe_aliases,
        DEDUPER: {"profile": "openrouter", "model": "vendor/dedup"},
    }
    monkeypatch.setattr(aliases, "load_user_aliases", lambda: dict(registry))


def _recipe(**fields: object) -> Recipe:
    values: dict[str, object] = {
        "name": "verified",
        "reviewers": ("rev-a", "rev-b"),
        "verifiers": (FIRST, SECOND),
        **fields,
    }
    return Recipe.model_validate(values)


def _answer(*lines: str) -> Scripted:
    return review_result([], Verdict.PASS, raw="\n".join(lines), cost=0.002)


def _concerns(*titles: str) -> Scripted:
    findings = [review_finding(title, Severity.CONCERN, CORRECT) for title in titles]
    return review_result(findings)


def _run(
    tmp_path: Path,
    script: dict[str, list[Scripted]],
    recipe: Recipe | None = None,
    progress: RecipeProgress | None = None,
) -> tuple[RecipeOutcome, ScriptedReviewCall]:
    scripted = ScriptedReviewCall(script)
    outcome = run_scripted(recipe or _recipe(), scripted, tmp_path, progress=progress)
    return outcome, scripted


def _verify_stages(outcome: RecipeOutcome, reviewer: str) -> list[RecipeStageResult]:
    return [s for s in outcome.stages if s.kind is StageKind.VERIFY and s.reviewer == reviewer]


def _sent(stage: RecipeStageResult) -> list[str]:
    return [f.title for f in stage.findings]


def _titles(outcome: RecipeOutcome, reviewer: str) -> tuple[list[str], list[str]]:
    """(gating, disputed) titles of one reviewer."""
    (one,) = [r for r in outcome.reviewers if r.reviewer == reviewer]
    return [f.title for f in one.kept], [d.finding.title for d in one.disputed]


# --- What is sent -------------------------------------------------------------------------


@pytest.mark.usefixtures("recipe_aliases")
def test_only_gating_concerns_are_sent_with_the_comb_template(tmp_path: Path) -> None:
    findings = [
        review_finding("gate", Severity.CONCERN, CORRECT),
        review_finding("fail", Severity.FAIL, CORRECT),
        review_finding("note", Severity.NOTE, CORRECT),
        review_finding("debt", Severity.CONCERN, ReviewCategory.TEST_DEBT.value),
    ]
    recipe = _recipe(keep_categories=(ReviewCategory.CORRECTNESS,))
    script = {
        "rev-a": [review_result(findings)],
        "rev-b": [review_result([], Verdict.PASS)],
        FIRST: [_answer("F1: KEEP")],
    }

    outcome, scripted = _run(tmp_path, script, recipe)

    (call,) = [c for c in scripted.calls if c.alias == FIRST]
    assert call.template == "comb"
    assert "gate" in call.inputs["findings"]
    assert _sent(_verify_stages(outcome, "rev-a")[0]) == ["gate"]


@pytest.mark.usefixtures("dedupe_alias")
def test_a_concern_both_reviewers_raised_is_not_sent(tmp_path: Path) -> None:
    script = {
        "rev-a": [_concerns("shared", "only-a")],
        "rev-b": [_concerns("shared-too")],
        DEDUPER: [_answer('{"groups": [["A1", "B1"]]}')],
        FIRST: [_answer("F1: KEEP")],
    }

    outcome, _ = _run(tmp_path, script, _recipe(dedupe=DEDUPER))

    assert _sent(_verify_stages(outcome, "rev-a")[0]) == ["only-a"]
    assert _sent(_verify_stages(outcome, "rev-b")[0]) == []


@pytest.mark.usefixtures("dedupe_alias")
@pytest.mark.parametrize(
    ("fields", "second_run", "dedupe_reply"),
    [
        ({}, ["b1"], None),
        ({"dedupe": DEDUPER}, ["b1"], "no json"),
        ({"dedupe": DEDUPER}, [], None),
    ],
    ids=["no-dedupe", "failed-dedupe", "dedupe-made-no-call"],
)
def test_with_no_groups_every_gating_concern_is_sent(
    tmp_path: Path, fields: dict[str, object], second_run: list[str], dedupe_reply: str | None
) -> None:
    script = {
        "rev-a": [_concerns("a1", "a2")],
        "rev-b": [_concerns(*second_run)],
        DEDUPER: [_answer(dedupe_reply or "unused")],
        FIRST: [_answer("F1: KEEP", "F2: KEEP")],
    }

    outcome, _ = _run(tmp_path, script, _recipe(**fields))

    assert _sent(_verify_stages(outcome, "rev-a")[0]) == ["a1", "a2"]
    assert _sent(_verify_stages(outcome, "rev-b")[0]) == second_run


@pytest.mark.usefixtures("recipe_aliases")
def test_nothing_to_verify_gives_ok_stages_with_no_call(tmp_path: Path) -> None:
    note = review_result([review_finding("note", Severity.NOTE)], Verdict.PASS)

    outcome, scripted = _run(tmp_path, {"rev-a": [note], "rev-b": [note]})

    stages = [s for s in outcome.stages if s.kind is StageKind.VERIFY]
    assert len(stages) == 4
    assert all(s.outcome is StageOutcome.OK and s.usage == StageUsage() for s in stages)
    assert scripted.aliases() == ["rev-a", "rev-b"]


@pytest.mark.usefixtures("recipe_aliases")
def test_a_failed_reviewer_run_has_no_verify_stage(tmp_path: Path) -> None:
    script = {
        "rev-a": [provider_error()],
        "rev-b": [_concerns("b1")],
        FIRST: [_answer("F1: DROP")],
        SECOND: [_answer("F1: DROP")],
    }

    outcome, _ = _run(tmp_path, script)

    assert _verify_stages(outcome, "rev-a") == []
    assert _titles(outcome, "rev-b") == ([], ["b1"])


# --- The rule -----------------------------------------------------------------------------


def _one_reviewer(*titles: str, **verifiers: list[Scripted]) -> dict[str, list[Scripted]]:
    """``rev-a`` raises *titles*; ``rev-b`` raises nothing."""
    return {
        "rev-a": [_concerns(*titles)],
        "rev-b": [review_result([], Verdict.PASS)],
        FIRST: verifiers.get("first", []),
        SECOND: verifiers.get("second", []),
    }


@pytest.mark.usefixtures("recipe_aliases")
def test_a_first_keep_gates_and_the_second_verifier_is_not_called(tmp_path: Path) -> None:
    script = _one_reviewer("a1", first=[_answer("F1: KEEP")])

    outcome, scripted = _run(tmp_path, script)

    assert _titles(outcome, "rev-a") == (["a1"], [])
    assert SECOND not in scripted.aliases()
    assert _verify_stages(outcome, "rev-a")[1].outcome is StageOutcome.OK


@pytest.mark.usefixtures("recipe_aliases")
def test_a_finding_is_disputed_only_when_both_drop_it(tmp_path: Path) -> None:
    script = _one_reviewer(
        "kept-by-second",
        "dropped-by-both",
        first=[_answer("F1: DROP — no", "F2: DROP — first reason")],
        second=[_answer("F1: KEEP", "F2: DROP — second reason")],
    )

    outcome, _ = _run(tmp_path, script)

    assert _titles(outcome, "rev-a") == (["kept-by-second"], ["dropped-by-both"])
    (disputed,) = outcome.reviewers[0].disputed
    assert disputed.reasons == ((FIRST, "first reason"), (SECOND, "second reason"))


@pytest.mark.usefixtures("recipe_aliases")
def test_a_finding_the_answer_leaves_out_is_undecided_and_gates(tmp_path: Path) -> None:
    script = _one_reviewer("left-out", "answered", first=[_answer("F2: KEEP")])

    outcome, _ = _run(tmp_path, script)

    assert _titles(outcome, "rev-a") == (["left-out", "answered"], [])
    merged = merge_recipe(outcome, "verified", "code", {})
    assert "| confirmed 1 / disputed 0 / undecided 1 |" in merged.raw_output


@pytest.mark.usefixtures("recipe_aliases")
def test_with_one_verifier_its_drop_is_enough(tmp_path: Path) -> None:
    script = _one_reviewer("a1", first=[_answer("F1: DROP")])

    outcome, _ = _run(tmp_path, script, _recipe(verifiers=(FIRST,)))

    assert _titles(outcome, "rev-a") == ([], ["a1"])


# --- Failures -----------------------------------------------------------------------------


@pytest.mark.usefixtures("recipe_aliases")
def test_a_failed_first_verifier_leaves_every_finding_gating(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    script = _one_reviewer("a1", "a2", first=[provider_error("quota")])

    with caplog.at_level(logging.WARNING):
        outcome, scripted = _run(tmp_path, script)

    assert _titles(outcome, "rev-a") == (["a1", "a2"], [])
    assert SECOND not in scripted.aliases()
    assert outcome.complete and "quota" in caplog.text


@pytest.mark.usefixtures("recipe_aliases")
def test_a_failed_second_verifier_disputes_nothing(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    script = _one_reviewer("a1", first=[_answer("F1: DROP")], second=[provider_error("quota")])

    with caplog.at_level(logging.WARNING):
        outcome, _ = _run(tmp_path, script)

    assert _titles(outcome, "rev-a") == (["a1"], [])
    assert outcome.complete and "quota" in caplog.text


@pytest.mark.usefixtures("recipe_aliases")
def test_an_answer_with_no_decision_line_fails_the_stage(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    script = _one_reviewer("a1", first=[_answer("I could not tell.")])

    with caplog.at_level(logging.WARNING):
        outcome, _ = _run(tmp_path, script)

    failed = _verify_stages(outcome, "rev-a")[0]
    assert failed.outcome is StageOutcome.CONFIG_FAILURE
    assert failed.reason == "the verifier's output has no parseable decision line"
    assert _titles(outcome, "rev-a") == (["a1"], [])
    assert outcome.complete and "no parseable decision line" in caplog.text


@pytest.mark.usefixtures("recipe_aliases")
def test_an_unexpected_error_propagates_with_the_finished_stages(tmp_path: Path) -> None:
    progress = RecipeProgress()
    script = _one_reviewer("a1", first=[RuntimeError("bug")])

    with pytest.raises(RuntimeError, match="bug"):
        _run(tmp_path, script, progress=progress)

    assert [s.kind for s in progress.stages] == [StageKind.REVIEW, StageKind.REVIEW]


@pytest.mark.usefixtures("recipe_aliases")
def test_a_disputed_finding_neither_is_listed_nor_sets_the_verdict(tmp_path: Path) -> None:
    script = _one_reviewer("a1", first=[_answer("F1: DROP")], second=[_answer("F1: DROP")])
    outcome, _ = _run(tmp_path, script)

    result = merge_recipe(outcome, "verified", "code", {})

    assert result.findings == []
    assert result.verdict is Verdict.PASS
