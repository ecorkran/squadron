"""A recipe reviewer that runs a Claude Code command (slice 957 Tasks 10 and 11)."""

from __future__ import annotations

import asyncio
import logging
from pathlib import Path

import pytest

from squadron.core.models import Effort
from squadron.metrology.recall_run_models import StageOutcome
from squadron.models import aliases
from squadron.models.aliases import ModelAlias
from squadron.providers.errors import ReviewNotPerformedError
from squadron.recipes.comb_call import ReviewCall, call_comb
from squadron.recipes.model_ref import RecipeRef, ReviewModelError, resolve_review_model_ref
from squadron.recipes.recipe import Recipe, ReviewerOptions
from squadron.recipes.recipe_merge import merge_recipe
from squadron.recipes.recipe_outcome import RecipeOutcome, RecipeProgress
from squadron.recipes.recipe_review import recipe_review_request
from squadron.recipes.recipe_runner import RecipeReviewCall, run_recipe
from squadron.recipes.stage_config import builtin_template, plan_recipe
from squadron.review.command_review.run import run_command_review
from squadron.review.models import ReviewResult, Verdict
from tests.providers.sdk.scripted_client import ScriptedClient
from tests.recipes.support import ScriptedReviewCall, review_finding, review_result
from tests.review.command_review.support import RANGE, answered

_COMMAND = ReviewerOptions(command="code-review")
_ALIASES: dict[str, ModelAlias] = {
    "cmd": {"profile": "sdk", "model": "claude-sonnet-5-6", "effort": Effort.high},
    "plain": {"profile": "openrouter", "model": "vendor/plain"},
    "no-effort": {"profile": "sdk", "model": "claude-sonnet-5-6"},
    "zero-effort": {"profile": "sdk", "model": "claude-sonnet-5-6", "effort": Effort.none},
    "no-tools": {
        "profile": "sdk",
        "model": "claude-sonnet-5-6",
        "effort": Effort.high,
        "tool_use": False,
    },
    "remote": {"profile": "openrouter", "model": "vendor/remote", "effort": Effort.high},
}


@pytest.fixture(autouse=True)
def command_aliases(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(aliases, "load_user_aliases", lambda: dict(_ALIASES))


def _recipe(*reviewers: str, options: ReviewerOptions = _COMMAND) -> Recipe:
    """*reviewers*, the first of which runs the command."""
    return Recipe(name="r", reviewers=reviewers, reviewer_options={reviewers[0]: options})


def _run(
    recipe: Recipe, tmp_path: Path, *, review: ReviewCall, command: ReviewCall | None
) -> RecipeOutcome:
    call = RecipeReviewCall(
        template=builtin_template("code"),
        inputs={"cwd": str(tmp_path), "diff": "HEAD~1"},
        options={"rules_content": "rules"},
        review_call=review,
        comb_call=call_comb,
        command_call=command,
    )
    return asyncio.run(
        run_recipe(
            recipe,
            call=call,
            plan=plan_recipe(recipe, call.template),
            changed_files=["a.py"],
            cwd=tmp_path,
            slow_after_s=60,
            progress=RecipeProgress(),
        )
    )


def _merged(outcome: RecipeOutcome) -> ReviewResult:
    return merge_recipe(outcome, "r", "code", {})


def _not_performed() -> ReviewNotPerformedError:
    error = ReviewNotPerformedError("no answer", tool_calls_made=4, duration_seconds=9.0)
    error.cost_usd = 0.2
    return error


# --- The runner ---------------------------------------------------------------------------


def test_each_reviewer_goes_to_its_own_call(tmp_path: Path) -> None:
    command = ScriptedReviewCall({"cmd": [review_result([review_finding("c1")])]})
    review = ScriptedReviewCall({"plain": [review_result([review_finding("p1")])]})

    outcome = _run(
        _recipe("cmd", "plain", options=ReviewerOptions(command="code-review", repeat=2)),
        tmp_path,
        review=review,
        command=command,
    )

    assert (command.aliases(), review.aliases()) == (["cmd", "cmd"], ["plain"])
    assert command.calls[0].inputs["diff"] == "HEAD~1"
    assert outcome.complete


@pytest.mark.parametrize(
    "reviewers", [("cmd",), ("cmd", "plain")], ids=["alone", "beside a reviewer that passed"]
)
def test_a_review_that_was_not_performed_is_a_failed_stage(
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
    reviewers: tuple[str, ...],
) -> None:
    command = ScriptedReviewCall({"cmd": [_not_performed()]})
    review = ScriptedReviewCall({"plain": [review_result([], Verdict.PASS)]})

    with caplog.at_level(logging.WARNING, logger="squadron.recipes.recipe_runner"):
        outcome = _run(_recipe(*reviewers), tmp_path, review=review, command=command)

    failed = outcome.stages[0]
    assert failed.outcome is StageOutcome.HARNESS_FAILURE
    usage = failed.usage
    assert (usage.cost_usd, usage.duration_s, usage.tool_calls) == (0.2, 9.0, 4)
    assert "no answer" in caplog.text
    assert not outcome.complete
    assert _merged(outcome).verdict is Verdict.UNKNOWN


def test_a_command_needs_its_call_before_any_reviewer_runs(tmp_path: Path) -> None:
    review = ScriptedReviewCall({"plain": [review_result([])]})
    recipe = Recipe(name="r", reviewers=("plain", "cmd"), reviewer_options={"cmd": _COMMAND})

    with pytest.raises(ValueError, match="reviewer cmd has command but no command call"):
        _run(recipe, tmp_path, review=review, command=None)

    assert review.calls == []


def test_production_requests_run_the_command_review(tmp_path: Path) -> None:
    request = recipe_review_request(
        _recipe("cmd"),
        template=builtin_template("code"),
        inputs={},
        options={},
        changed_files=[],
        cwd=tmp_path,
        slow_after_s=60,
    )
    assert request.call.command_call is run_command_review


# --- What the recipe refuses (D2) ---------------------------------------------------------


def _resolve(
    tmp_path: Path,
    alias: str,
    template: str | None = "code",
    effort: Effort | None = None,
    **flags: bool,
) -> RecipeRef:
    (tmp_path / "r.yaml").write_text(
        f"name: r\nreviewers: [{alias}]\nreviewer_options:\n  {alias}: {{command: code-review}}\n"
    )
    ref = resolve_review_model_ref(
        "r",
        profile_source=False,
        search_dirs=[tmp_path],
        template=None if template is None else builtin_template(template),
        has_diff=flags.get("has_diff", True),
        explicit_profile=None,
        no_tools=False,
        caller_rules=flags.get("caller_rules", False),
        effort=effort,
    )
    assert isinstance(ref, RecipeRef)
    return ref


@pytest.mark.parametrize("template", ["code", None], ids=["review", "pipeline load"])
@pytest.mark.parametrize(
    ("alias", "reason"),
    [
        ("remote", "Claude SDK profile"),
        ("no-tools", "tool_use = false"),
        ("no-effort", "effort level"),
        ("zero-effort", "effort level"),
    ],
)
def test_an_alias_that_cannot_run_the_command_is_refused(
    tmp_path: Path, alias: str, reason: str, template: str | None
) -> None:
    with pytest.raises(ReviewModelError, match=reason) as caught:
        _resolve(tmp_path, alias, template)
    assert "recipe 'r'" in str(caught.value) and f"reviewer '{alias}'" in str(caught.value)


@pytest.mark.parametrize(
    ("template", "flags", "reason"),
    [
        ("slice", {}, "template 'slice' is refused"),
        ("code", {"has_diff": False}, "needs a diff"),
        ("code", {"caller_rules": True}, "would not get the rules"),
    ],
)
def test_a_review_the_command_cannot_do_is_refused(
    tmp_path: Path, template: str, flags: dict[str, bool], reason: str
) -> None:
    with pytest.raises(ReviewModelError, match=reason) as caught:
        _resolve(tmp_path, "cmd", template, **flags)
    assert "recipe 'r'" in str(caught.value) and "reviewer 'cmd'" in str(caught.value)


def test_a_command_recipe_that_can_run_passes(tmp_path: Path) -> None:
    assert _resolve(tmp_path, "cmd").recipe.command("cmd") == "code-review"
    assert _resolve(tmp_path, "cmd", None)


def test_the_callers_rules_refuse_no_other_recipe(tmp_path: Path) -> None:
    (tmp_path / "p.yaml").write_text("name: p\nreviewers: [plain]\n")
    ref = resolve_review_model_ref(
        "p",
        profile_source=False,
        search_dirs=[tmp_path],
        template=builtin_template("code"),
        has_diff=True,
        explicit_profile=None,
        no_tools=False,
        caller_rules=True,
    )
    assert isinstance(ref, RecipeRef)


# --- An effort asked for in this review (slice 958 D5) ------------------------------------


@pytest.mark.parametrize("template", ["code", None], ids=["review", "pipeline load"])
@pytest.mark.parametrize("alias", ["no-effort", "zero-effort"])
def test_an_asked_effort_lets_an_alias_without_one_run_the_command(
    tmp_path: Path, alias: str, template: str | None
) -> None:
    assert _resolve(tmp_path, alias, template, effort=Effort.low).reviewer_effort is Effort.low


@pytest.mark.parametrize("alias", ["cmd", "no-effort"])
def test_the_command_is_refused_at_none(tmp_path: Path, alias: str) -> None:
    with pytest.raises(ReviewModelError, match="needs an effort level; 'none' was asked for"):
        _resolve(tmp_path, alias, effort=Effort.none)


def test_the_asked_effort_is_the_one_on_the_command_line(
    changed_repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    client = ScriptedClient(answered(findings=[])).install(monkeypatch)
    recipe = _recipe("cmd")
    request = recipe_review_request(
        recipe,
        template=builtin_template("code"),
        inputs={"diff": RANGE, "cwd": str(changed_repo)},
        options={},
        changed_files=["totals.py"],
        cwd=changed_repo,
        slow_after_s=60,
        reviewer_effort=Effort.low,
    )

    outcome = asyncio.run(
        run_recipe(
            recipe,
            call=request.call,
            plan=plan_recipe(recipe, request.call.template),
            changed_files=request.changed_files,
            cwd=changed_repo,
            slow_after_s=60,
            progress=RecipeProgress(),
        )
    )

    assert client.queries[0].startswith("/code-review low ")
    assert outcome.stages[0].effort_sent is Effort.low
