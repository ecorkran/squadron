"""The review action's recipe path: usage, success, failures, loops and the cost cap (434)."""

from __future__ import annotations

import logging
from dataclasses import replace
from pathlib import Path
from typing import cast
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from squadron.config.keys import COST_CAP_KEY
from squadron.config.manager import set_config
from squadron.core.models import Effort
from squadron.core.usage import CostBasis, TokenUsage, UsageRecord
from squadron.metrology.project_id import ProjectId, ProjectIdSource
from squadron.metrology.recall_run_models import StageOutcome
from squadron.metrology.recipe_review_models import RecipeReview
from squadron.models import aliases
from squadron.pipeline.actions import ActionType
from squadron.pipeline.actions.review import ReviewAction
from squadron.pipeline.actions.review_outputs import FINDING_REVIEWERS
from squadron.pipeline.actions.review_recipe import (
    RECIPE_METADATA_KEY,
    RecipePart,
    RecipePartAborted,
    recipe_usage_record,
    run_recipe_part,
)
from squadron.pipeline.actions.review_rounds import RANGE_END_KEY
from squadron.pipeline.control_params import PARENT_CONFLICT_RULING
from squadron.pipeline.executor import ExecutionStatus, PipelineResult, execute_pipeline
from squadron.pipeline.failure_kind import FAILURE_KIND_KEY, FailureKind
from squadron.pipeline.models import ActionContext, ActionResult, PipelineDefinition, StepConfig
from squadron.pipeline.resolver import ModelResolver
from squadron.pipeline.usage_capture import UsageCapture
from squadron.project_rules.render import RULES_SEPARATOR
from squadron.providers.base import USAGE_KEY, ProviderCapabilities
from squadron.recipes import recipe_review
from squadron.recipes.model_ref import RecipeRef
from squadron.recipes.recipe import load_recipe
from squadron.recipes.recipe_merge import NOT_GATING_HEADING
from squadron.recipes.recipe_outcome import RecipeStageResult
from squadron.recipes.recipe_search import PROJECT_RECIPES_DIR, shipped_recipes_dir
from squadron.recipes.stage_config import builtin_template
from squadron.review.addressed.judge import JudgeLegResult
from squadron.review.models import ReviewResult, Severity, Verdict
from squadron.review.persistence import NO_GATING_FINDINGS_LINE, REVIEWS_DIR
from tests.pipeline.actions.line_pass_support import (
    CONFIRMED,
    DISPUTED,
    LINE_PASS_VERIFIED,
    STEP_RULES,
    X_DEBT,
    decisions,
    prepare_repo,
    run_line_pass_review,
    verified_script,
)
from tests.pipeline.actions.round_check_support import (
    WHOLE_RANGE,
    earlier_finding,
    git,
    later_round_repo,
)
from tests.pipeline.actions.round_scope_support import (
    add_untouched_file,
    inside_finding,
    outside_finding,
)
from tests.recipes.conftest import RECIPE_ALIASES
from tests.recipes.support import (
    COMBS,
    RECIPE_NAME,
    RECIPE_TEXT,
    REVIEWERS,
    FakeRecipeSink,
    Scripted,
    ScriptedReviewCall,
    decisions_text,
    defect_repo,
    provider_error,
    provider_error_with_spend,
    review_finding,
    review_result,
    run_scripted,
)

# Far larger than any scripted stage's cost, so a record that holds it holds the judge's.
_JUDGE_COST = 1000.0
_JUDGE_USAGE = UsageRecord(
    model="sonnet",
    alias=None,
    profile=None,
    effort=None,
    turns=1,
    duration_seconds=None,
    usage=TokenUsage(),
    cost_usd=_JUDGE_COST,
    cost_basis=CostBasis.PROVIDER,
)
PROJECT = ProjectId(value="github.com/x/fixture", source=ProjectIdSource.REMOTE)
A1 = review_finding("a1")
B1 = review_finding("b1")
B_FAIL = review_finding("b-fail", Severity.FAIL)


def comb(*pairs: tuple[str, str], cost: float | None = 0.002) -> Scripted:
    return review_result([], Verdict.PASS, raw=decisions_text(*pairs), cost=cost)


def _script(**overrides: list[Scripted]) -> dict[str, list[Scripted]]:
    script: dict[str, list[Scripted]] = {
        "rev-a": [review_result([A1])],
        "rev-b": [review_result([B_FAIL], Verdict.FAIL)],
        "comb-1": [comb(("F1", "KEEP"))],
        "comb-2": [comb(("F1", "KEEP"))],
    }
    script.update(overrides)
    return script


def _install_recipe(root: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setattr(aliases, "load_user_aliases", lambda: dict(RECIPE_ALIASES))
    recipes = root / PROJECT_RECIPES_DIR
    recipes.mkdir(parents=True)
    (recipes / f"{RECIPE_NAME}.yaml").write_text(RECIPE_TEXT, encoding="utf-8")
    monkeypatch.setattr(recipe_review, "derive_project_id", lambda cwd: PROJECT)
    return root


@pytest.fixture
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, patch_config_paths: dict[str, Path]) -> Path:
    return _install_recipe(defect_repo(tmp_path / "repo"), monkeypatch)


@pytest.fixture
def later_repo(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, patch_config_paths: dict[str, Path]
) -> Path:
    """The recipe repo with an earlier range end and a revise commit after it (954)."""
    return _install_recipe(later_round_repo(tmp_path / "repo"), monkeypatch)


def _scripted(monkeypatch: pytest.MonkeyPatch, **overrides: list[Scripted]) -> ScriptedReviewCall:
    scripted = ScriptedReviewCall(_script(**overrides))
    monkeypatch.setattr(recipe_review, "run_review_with_profile", scripted)
    return scripted


def _context(
    repo: Path, sink: FakeRecipeSink, resolver: ModelResolver | None = None, **params: object
) -> ActionContext:
    return ActionContext(
        pipeline_name="p",
        run_id="run-1",
        params={"template": "code", "diff": "HEAD~1", **params},
        step_name="review",
        step_index=0,
        prior_outputs={},
        resolver=resolver or ModelResolver(),
        cf_client=MagicMock(),
        cwd=str(repo),
        usage_capture=UsageCapture(set()),
        recipe_sink=sink,
    )


async def _execute(context: ActionContext) -> ActionResult:
    return await ReviewAction().execute(context)


def _recipe_ref(repo: Path) -> RecipeRef:
    path = repo / PROJECT_RECIPES_DIR / f"{RECIPE_NAME}.yaml"
    return RecipeRef(recipe=load_recipe(path), path=path)


def _review_files(repo: Path) -> list[Path]:
    return sorted((repo / REVIEWS_DIR).glob("*.md"))


def _read_review(result: ActionResult, repo: Path) -> str:
    """The saved review file's text; it must be inside the test's repo."""
    path = Path(str(result.outputs["review_file"]))
    assert path.resolve().is_relative_to(repo.resolve())
    return path.read_text(encoding="utf-8")


def _recipe_metadata(result: ActionResult) -> dict[str, object]:
    metadata = result.metadata[RECIPE_METADATA_KEY]
    assert isinstance(metadata, dict)
    return cast(dict[str, object], metadata)


def _record(sink: FakeRecipeSink) -> RecipeReview:
    ((record, _raw),) = sink.writes
    return record


# --- D9 usage record ---------------------------------------------------------------


def _stages(tmp_path: Path, **overrides: list[Scripted]) -> tuple[RecipeStageResult, ...]:
    recipe = load_recipe(_recipe_file(tmp_path))
    return run_scripted(recipe, ScriptedReviewCall(_script(**overrides)), tmp_path).stages


def _recipe_file(tmp_path: Path) -> Path:
    path = tmp_path / "recipes" / f"{RECIPE_NAME}.yaml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(RECIPE_TEXT, encoding="utf-8")
    return path


@pytest.mark.parametrize("effort", [Effort.low, None])
def test_usage_record_names_the_asked_effort(repo: Path, tmp_path: Path, effort: Effort | None) -> None:
    assert recipe_usage_record(RECIPE_NAME, _stages(tmp_path), effort).effort is effort


def test_usage_record_all_priced(repo: Path, tmp_path: Path) -> None:
    record = recipe_usage_record(RECIPE_NAME, _stages(tmp_path))
    assert record.alias == RECIPE_NAME and record.model is None
    assert record.cost_usd is not None and round(record.cost_usd, 6) == round(2 * 0.01 + 4 * 0.002, 6)
    assert record.turns == 6 and record.duration_seconds == 12.0


def test_usage_record_one_unpriced_is_a_floor_and_warns(
    repo: Path, tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    stages = _stages(tmp_path, **{"comb-2": [comb(("F1", "KEEP"), cost=None)]})
    with caplog.at_level(logging.WARNING, logger="squadron.pipeline.actions.review_recipe"):
        record = recipe_usage_record(RECIPE_NAME, stages)
    assert record.cost_usd is not None and round(record.cost_usd, 6) == round(2 * 0.01 + 2 * 0.002, 6)
    (warning,) = [r.getMessage() for r in caplog.records if r.levelno == logging.WARNING]
    assert "comb rev-a > comb-1 > comb-2" in warning and "comb rev-b > comb-1 > comb-2" in warning


def test_usage_record_none_priced_has_no_cost(repo: Path, tmp_path: Path) -> None:
    script: dict[str, list[Scripted]] = {
        "rev-a": [review_result([A1], cost=None)],
        "rev-b": [review_result([B_FAIL], Verdict.FAIL, cost=None)],
        "comb-1": [comb(("F1", "KEEP"), cost=None)],
        "comb-2": [comb(("F1", "KEEP"), cost=None)],
    }
    assert recipe_usage_record(RECIPE_NAME, _stages(tmp_path, **script)).cost_usd is None


def test_usage_record_mixed_bases_is_none(repo: Path, tmp_path: Path) -> None:
    provider, alias = review_result([A1]), review_result([B_FAIL], Verdict.FAIL)
    provider.cost_basis, alias.cost_basis = CostBasis.PROVIDER, CostBasis.ALIAS_PRICING
    stages = _stages(tmp_path, **{"rev-a": [provider], "rev-b": [alias]})
    assert recipe_usage_record(RECIPE_NAME, stages).cost_basis is None
    same = _stages(tmp_path / "same", **{"rev-a": [provider], "rev-b": [provider]})
    only_reviews = [s for s in same if s.kind.value == "review"]
    assert recipe_usage_record(RECIPE_NAME, only_reviews).cost_basis is CostBasis.PROVIDER


# --- success path --------------------------------------------------------------------


@pytest.mark.parametrize("via", ["action_model", "pipeline_model"])
@pytest.mark.asyncio
async def test_recipe_name_runs_the_recipe(
    repo: Path, monkeypatch: pytest.MonkeyPatch, via: str
) -> None:
    scripted = _scripted(monkeypatch)
    sink = FakeRecipeSink()
    if via == "action_model":
        context = _context(repo, sink, model=RECIPE_NAME)
    else:
        context = _context(repo, sink, ModelResolver(pipeline_model=RECIPE_NAME))
    result = await _execute(context)
    assert result.success and result.verdict == Verdict.FAIL.value
    assert len(scripted.calls) == 6
    record = _record(sink)
    assert result.metadata[RECIPE_METADATA_KEY] == {
        "name": RECIPE_NAME,
        "complete": True,
        "record_id": record.record_id,
    }
    usage = result.metadata[USAGE_KEY]
    assert isinstance(usage, dict) and usage["alias"] == RECIPE_NAME and usage["model"] is None
    assert record.run_id == "run-1" and record.step_name == "review" and record.iteration is None
    (review_file,) = _review_files(repo)
    assert record.review_file == str(review_file)
    text = review_file.read_text(encoding="utf-8")
    assert f"aiModel: {RECIPE_NAME}" in text and "aiRecipe: true" in text and "## Recipe" in text
    comb_calls = [c for c in scripted.calls if c.alias.startswith("comb")]
    assert all(c.inputs["changed_files"] == "src/app.py" for c in comb_calls)
    findings = [cast(dict[str, object], f) for f in result.findings]
    assert [f[FINDING_REVIEWERS] for f in findings] == [("rev-a",), ("rev-b",)]


@pytest.mark.parametrize("ruling", ["The parent wins.", None])
@pytest.mark.asyncio
async def test_every_reviewer_stage_gets_the_parent_conflict_ruling(
    repo: Path, monkeypatch: pytest.MonkeyPatch, ruling: str | None
) -> None:
    scripted = _scripted(monkeypatch)
    params = {} if ruling is None else {PARENT_CONFLICT_RULING: ruling}

    await _execute(_context(repo, FakeRecipeSink(), model=RECIPE_NAME, **params))

    reviewer_calls = [c for c in scripted.calls if c.alias in REVIEWERS]
    assert len(reviewer_calls) == len(REVIEWERS)
    assert [c.ruling for c in reviewer_calls] == [ruling] * len(REVIEWERS)


@pytest.mark.asyncio
async def test_failing_input_validation_makes_no_stage_call(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    scripted = _scripted(monkeypatch)
    sink = FakeRecipeSink()
    result = await _execute(_context(repo, sink, model=RECIPE_NAME, input="missing.md"))
    assert not result.success and "missing.md" in (result.error or "")
    assert scripted.calls == [] and sink.writes == []


@pytest.mark.asyncio
async def test_recipe_with_explicit_profile_is_refused_at_execution(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    scripted = _scripted(monkeypatch)
    result = await _execute(_context(repo, FakeRecipeSink(), model=RECIPE_NAME, profile="openrouter"))
    assert not result.success and "profile 'openrouter' is refused" in (result.error or "")
    assert scripted.calls == []


# --- D5 failed stages through the action ------------------------------------------------


@pytest.mark.asyncio
async def test_one_reviewer_fails_and_a_concern_is_kept_succeeds_with_fail(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _scripted(monkeypatch, **{"rev-b": [provider_error("quota exceeded")]})
    sink = FakeRecipeSink()
    result = await _execute(_context(repo, sink, model=RECIPE_NAME))
    assert result.success and result.verdict == Verdict.FAIL.value
    assert _recipe_metadata(result)["complete"] is False
    text = _review_files(repo)[0].read_text(encoding="utf-8")
    assert "harness_failure" in text and "quota exceeded" in text and "recipeComplete: false" in text
    record = _record(sink)
    assert not record.complete
    assert [s.outcome for s in record.stages if s.alias == "rev-b"] == [StageOutcome.HARNESS_FAILURE]


@pytest.mark.parametrize(
    "overrides",
    [
        {"rev-a": [provider_error()], "comb-1": [comb(("F1", "DROP"))]},  # nothing kept
        {"rev-a": [provider_error()], "rev-b": [provider_error()]},  # every reviewer fails
    ],
)
@pytest.mark.asyncio
async def test_incomplete_with_nothing_kept_fails_and_still_writes_file_and_record(
    repo: Path, monkeypatch: pytest.MonkeyPatch, overrides: dict[str, list[Scripted]]
) -> None:
    _scripted(monkeypatch, **overrides)
    sink = FakeRecipeSink()
    result = await _execute(_context(repo, sink, model=RECIPE_NAME))
    assert not result.success and result.verdict == Verdict.UNKNOWN.value
    assert "review rev-a" in (result.error or "")
    assert USAGE_KEY in result.metadata
    assert len(_review_files(repo)) == 1
    record = _record(sink)
    assert record.verdict is Verdict.UNKNOWN and not record.complete


@pytest.mark.asyncio
async def test_failed_comb_keeps_input_marked_and_next_comb_runs(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    scripted = _scripted(monkeypatch, **{"comb-1": [provider_error("comb down"), comb(("F1", "KEEP"))]})
    sink = FakeRecipeSink()
    result = await _execute(_context(repo, sink, model=RECIPE_NAME))
    assert result.success and scripted.aliases()[:3] == ["rev-a", "comb-1", "comb-2"]
    text = _review_files(repo)[0].read_text(encoding="utf-8")
    assert "not combed: comb-1 failed" in text and "recipeComplete: false" in text
    record = _record(sink)
    assert record.stages[1].outcome is StageOutcome.HARNESS_FAILURE and not record.complete


@pytest.mark.asyncio
async def test_partial_decisions_are_kept_as_undecided_and_complete(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    two = review_result([A1, review_finding("a2")])
    _scripted(monkeypatch, **{"rev-a": [two], "comb-1": [comb(("F1", "KEEP"))]})
    sink = FakeRecipeSink()
    result = await _execute(_context(repo, sink, model=RECIPE_NAME))
    text = _review_files(repo)[0].read_text(encoding="utf-8")
    assert "### [CONCERN] a2" in text and "undecided 1" in text
    assert _recipe_metadata(result)["complete"] is True
    assert _record(sink).complete


@pytest.mark.asyncio
async def test_repeated_and_unknown_ids_are_counted_and_warned(
    repo: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    noisy = comb(("F1", "KEEP"), ("F1", "DROP"), ("F7", "KEEP"))
    _scripted(monkeypatch, **{"comb-1": [noisy, comb(("F1", "KEEP"))]})
    sink = FakeRecipeSink()
    with caplog.at_level(logging.WARNING, logger="squadron.recipes.recipe_runner"):
        await _execute(_context(repo, sink, model=RECIPE_NAME))
    stage = _record(sink).stages[1]
    assert (stage.duplicate_decisions, stage.unknown_ids) == (1, 1)
    assert stage.decisions["F1"].verdict.value == "KEEP"
    assert any("repeated 1" in r.getMessage() and "1 unknown" in r.getMessage() for r in caplog.records)
    assert "comb rev-a > comb-1" in _review_files(repo)[0].read_text(encoding="utf-8")


@pytest.mark.asyncio
async def test_unexpected_exception_writes_aborted_record_and_stamps_spend(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _scripted(monkeypatch, **{"rev-b": [RuntimeError("parse bug")]})
    sink = FakeRecipeSink()
    result = await _execute(_context(repo, sink, model=RECIPE_NAME))
    assert not result.success and result.error == "parse bug"
    usage = result.metadata[USAGE_KEY]
    assert isinstance(usage, dict) and usage["cost_usd"] == pytest.approx(0.01 + 2 * 0.002)
    assert _record(sink).aborted == "parse bug" and _review_files(repo) == []


@pytest.mark.asyncio
async def test_empty_scope_makes_no_call_and_no_record(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    scripted = _scripted(monkeypatch)
    sink = FakeRecipeSink()
    result = await _execute(_context(repo, sink, model=RECIPE_NAME, diff="HEAD..HEAD"))
    assert not result.success and scripted.calls == [] and sink.writes == []


# --- executor: loops and the cost cap -------------------------------------------------------


def _loop_pipeline(loop: dict[str, object], model: str = RECIPE_NAME) -> PipelineDefinition:
    step = StepConfig(
        step_type="review",
        name="review",
        config={"template": "code", "model": model, "loop": loop},
    )
    return PipelineDefinition(name="recipe-loop", description="t", params={}, steps=[step])


async def _run_pipeline(
    repo: Path, definition: PipelineDefinition, sink: FakeRecipeSink
) -> PipelineResult:
    return await execute_pipeline(
        definition,
        {"diff": "HEAD~1"},
        resolver=ModelResolver(),
        cf_client=MagicMock(),  # type: ignore[arg-type]
        cwd=str(repo),
        runs_dir=repo / "runs",
        recipe_sink=sink,
    )


@pytest.mark.asyncio
async def test_revise_loop_runs_every_stage_in_each_round(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    scripted = _scripted(monkeypatch)
    sink = FakeRecipeSink()
    result = await _run_pipeline(repo, _loop_pipeline({"max": 2, "until": "review.pass"}), sink)
    assert result.status is ExecutionStatus.FAILED  # FAIL both rounds: exhausted
    assert len(scripted.calls) == 12
    assert [r.iteration for r, _ in sink.writes] == [1, 2]


@pytest.mark.asyncio
async def test_loop_passes_once_every_gating_finding_is_disputed(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    script = verified_script(
        **{
            "haiku-xhigh": [review_result([CONFIRMED]), review_result([DISPUTED])],
            "haiku": [review_result([], Verdict.PASS), review_result([], Verdict.PASS)],
            "sol-r": [decisions(("F1", "KEEP")), decisions(("F1", "DROP"))],
        }
    )
    monkeypatch.setattr(recipe_review, "run_review_with_profile", ScriptedReviewCall(script))
    loop: dict[str, object] = {"max": 3, "until": "review.pass"}
    result = await _run_pipeline(repo, _loop_pipeline(loop, LINE_PASS_VERIFIED), FakeRecipeSink())
    assert result.status is ExecutionStatus.COMPLETED
    (step,) = result.step_results
    (first_round,) = step.prior_rounds
    assert [r.verdict for r in first_round] == [Verdict.CONCERNS.value]
    assert [r.verdict for r in step.action_results] == [Verdict.PASS.value]
    assert step.iteration == 2


@pytest.mark.asyncio
async def test_incomplete_last_round_is_never_accepted(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    concern_only = review_result([B1])
    _scripted(monkeypatch, **{"rev-a": [provider_error()], "rev-b": [concern_only]})
    loop: dict[str, object] = {
        "max": 1,
        "until": "review.pass",
        "accept_if": "review.concerns_or_better",
    }
    result = await _run_pipeline(repo, _loop_pipeline(loop), FakeRecipeSink())
    (step,) = result.step_results
    assert step.exhausted and not step.accepted
    assert step.status is ExecutionStatus.FAILED
    assert step.action_results[0].verdict == Verdict.FAIL.value


@pytest.mark.parametrize("unpriced", [False, True])
@pytest.mark.asyncio
async def test_cost_cap_below_the_recipe_total_stops_the_run(
    repo: Path, monkeypatch: pytest.MonkeyPatch, unpriced: bool
) -> None:
    set_config(COST_CAP_KEY, "0.01", project=True, cwd=str(repo))
    overrides = {"comb-2": [comb(("F1", "KEEP"), cost=None)]} if unpriced else {}
    _scripted(monkeypatch, **overrides)
    step = StepConfig(
        step_type="review", name="review", config={"template": "code", "model": RECIPE_NAME}
    )
    after = StepConfig(
        step_type="review", name="never", config={"template": "code", "model": RECIPE_NAME}
    )
    definition = PipelineDefinition(name="cap", description="t", params={}, steps=[step, after])
    result = await _run_pipeline(repo, definition, FakeRecipeSink())
    assert result.status is ExecutionStatus.FAILED
    assert [s.step_name for s in result.step_results] == ["review"]
    failed = result.step_results[-1].action_results[0]
    assert failed.metadata[FAILURE_KIND_KEY] == FailureKind.COST_CAP.value
    spent = 2 * 0.01 + (2 if unpriced else 4) * 0.002
    assert f"run spent ${spent:.2f}" in (failed.error or "")


@pytest.mark.asyncio
async def test_aborted_part_stamps_the_spend_of_earlier_parts(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A later part's abort must not drop what the earlier parts spent (D9)."""
    _scripted(monkeypatch, **{"rev-b": [review_result([B_FAIL], Verdict.FAIL), RuntimeError("bug")]})
    context = _context(repo, FakeRecipeSink())
    spent: list[RecipeStageResult] = []
    part = RecipePart(
        ref=replace(_recipe_ref(repo), reviewer_effort=Effort.low),
        template=builtin_template("code"),
        inputs={"cwd": str(repo), "diff": "HEAD~1"},
        rules_content=None,
        allowed_tools=None,
        changed_files=["src/app.py"],
        spent=spent,
    )

    async def save(result: ReviewResult) -> str | None:
        return None

    def to_result(result: ReviewResult, review_file: str | None) -> ActionResult:
        return ActionResult(
            success=True, action_type="review", outputs={}, verdict=result.verdict.value
        )

    finished = await run_recipe_part(
        part, context, save=save, to_action_result=to_result, pricing_warned=set()
    )
    usage = finished.metadata[USAGE_KEY]
    assert isinstance(usage, dict) and usage["effort"] == Effort.low
    with pytest.raises(RecipePartAborted) as raised:
        await run_recipe_part(
            part, context, save=save, to_action_result=to_result, pricing_warned=set()
        )
    record = raised.value.record
    assert record is not None and record.cost_usd is not None
    assert record.effort is Effort.low
    # Part 1: two reviews and four combs; part 2: rev-a and its two combs before rev-b raised.
    assert record.cost_usd == pytest.approx(2 * 0.01 + 4 * 0.002 + 0.01 + 2 * 0.002)


def test_usage_record_counts_failed_stage_spend_and_ignores_silent_failures(
    repo: Path, tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    spent = _stages(tmp_path / "spent", **{"rev-b": [provider_error_with_spend(cost=0.03)]})
    record = recipe_usage_record(RECIPE_NAME, spent)
    assert record.cost_usd == pytest.approx(0.01 + 2 * 0.002 + 0.03)
    assert record.usage.prompt == 500
    silent = _stages(tmp_path / "silent", **{"rev-b": [provider_error()]})
    with caplog.at_level(logging.WARNING, logger="squadron.pipeline.actions.review_recipe"):
        record = recipe_usage_record(RECIPE_NAME, silent)
    assert record.cost_usd == pytest.approx(0.01 + 2 * 0.002)
    adapter = "squadron.pipeline.actions.review_recipe"
    assert not [r for r in caplog.records if r.name == adapter]  # not "unpriced"


@pytest.mark.asyncio
async def test_tool_less_recipe_step_is_refused_before_any_call(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    scripted = _scripted(monkeypatch)
    result = await _execute(_context(repo, FakeRecipeSink(), model=RECIPE_NAME, allowed_tools=[]))
    assert not result.success and "tool-less review" in (result.error or "")
    assert scripted.calls == []


@pytest.mark.asyncio
async def test_a_command_recipe_with_the_steps_own_rules_is_refused_before_any_call(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    text = f"name: {RECIPE_NAME}\nreviewers: [sonnet-high]\nreviewer_options:\n"
    text += "  sonnet-high: {command: code-review}\n"
    (repo / PROJECT_RECIPES_DIR / f"{RECIPE_NAME}.yaml").write_text(text, encoding="utf-8")
    command = AsyncMock()
    monkeypatch.setattr(recipe_review, "run_command_review", command)
    result = await _execute(
        _context(repo, FakeRecipeSink(), model=RECIPE_NAME, rules_content="Use tabs.")
    )
    assert not result.success and "would not get the rules" in (result.error or "")
    command.assert_not_called()


@pytest.mark.asyncio
async def test_tools_false_reviewer_on_a_provider_that_keeps_its_tools_is_refused_before_any_call(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    reviewer = REVIEWERS[0]
    text = f"{RECIPE_TEXT}reviewer_options:\n  {reviewer}: {{tools: false}}\n"
    (repo / PROJECT_RECIPES_DIR / f"{RECIPE_NAME}.yaml").write_text(text, encoding="utf-8")
    scripted = _scripted(monkeypatch)
    provider = MagicMock()
    provider.capabilities = ProviderCapabilities(can_read_files=True, honors_empty_tools=False)
    with patch("squadron.pipeline.actions.tool_support.get_provider", return_value=provider):
        result = await _execute(_context(repo, FakeRecipeSink(), model=RECIPE_NAME))
    assert not result.success
    assert result.metadata[FAILURE_KIND_KEY] == FailureKind.TOOL_ISOLATION.value
    assert f"reviewer_options.{reviewer}.tools: false" in (result.error or "")
    assert scripted.calls == []


# --- Slice 437: the shipped haiku-line-pass recipe through the action -----------------------


@pytest.fixture
def line_repo(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, patch_config_paths: dict[str, Path]
) -> Path:
    return prepare_repo(tmp_path, monkeypatch)


@pytest.mark.asyncio
async def test_line_pass_recipe_file_record_and_calls(
    line_repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    sink = FakeRecipeSink()
    result, scripted = await run_line_pass_review(line_repo, monkeypatch, sink)
    assert result.success and result.verdict == Verdict.FAIL.value
    (review_file,) = _review_files(line_repo)
    text = review_file.read_text(encoding="utf-8")
    assert "## Recipe" in text and NOT_GATING_HEADING in text
    assert len([line for line in text.splitlines() if line.startswith("| review ")]) == 2
    table = text.split(NOT_GATING_HEADING, 1)[1]
    assert "x-debt" in table and "h-other" in table
    record = _record(sink)
    assert record.keep_categories is not None and record.review_file == str(review_file)
    by_alias = {call.alias: call for call in scripted.calls if call.template == "code"}
    assert [call.alias for call in scripted.calls if call.template == "dedupe"] == ["haiku"]
    shipped = (shipped_recipes_dir() / "line-pass.rules.md").read_text(encoding="utf-8")
    step_rules = by_alias["haiku-xhigh"].rules_content
    assert step_rules is not None and STEP_RULES in step_rules
    assert by_alias["haiku"].no_tools is True
    assert by_alias["haiku"].rules_content == f"{step_rules}{RULES_SEPARATOR}{shipped}"


@pytest.mark.asyncio
async def test_failed_line_pass_with_a_gating_finding_warns_and_fails(
    line_repo: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.WARNING, logger="squadron.recipes.recipe_runner")
    sink = FakeRecipeSink()
    result, _ = await run_line_pass_review(
        line_repo, monkeypatch, sink, haiku=[provider_error("line pass down")]
    )
    assert result.success and result.verdict == Verdict.FAIL.value
    assert any("haiku" in r.getMessage() and "line pass down" in r.getMessage() for r in caplog.records)
    text = _review_files(line_repo)[0].read_text(encoding="utf-8")
    assert "harness_failure" in text and "recipeComplete: false" in text
    record = _record(sink)
    assert not record.complete
    failed = [s.alias for s in record.stages if s.outcome is StageOutcome.HARNESS_FAILURE]
    assert failed == ["haiku"]
    assert not record.stages[-1].made_call  # one reviewer left: nothing to dedupe
    assert _recipe_metadata(result)["complete"] is False


@pytest.mark.asyncio
async def test_failed_line_pass_with_only_not_gating_findings_is_unknown(
    line_repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    sink = FakeRecipeSink()
    result, _ = await run_line_pass_review(
        line_repo,
        monkeypatch,
        sink,
        **{"haiku-xhigh": [review_result([X_DEBT])], "haiku": [provider_error("line pass down")]},
    )
    assert not result.success and result.verdict == Verdict.UNKNOWN.value
    text = _review_files(line_repo)[0].read_text(encoding="utf-8")
    assert NO_GATING_FINDINGS_LINE.format(count=1) in text.split("## Findings", 1)[1]
    assert _record(sink).verdict is Verdict.UNKNOWN


@pytest.mark.asyncio
async def test_dedupe_alias_on_a_provider_that_keeps_its_tools_is_refused_before_any_call(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    reviewer = REVIEWERS[0]
    text = f"name: {RECIPE_NAME}\nreviewers: [{reviewer}]\n"
    text += f"reviewer_options:\n  {reviewer}: {{repeat: 2}}\ndedupe: {COMBS[0]}\n"
    (repo / PROJECT_RECIPES_DIR / f"{RECIPE_NAME}.yaml").write_text(text, encoding="utf-8")
    scripted = _scripted(monkeypatch)
    provider = MagicMock()
    provider.capabilities = ProviderCapabilities(can_read_files=True, honors_empty_tools=False)
    with patch("squadron.pipeline.actions.tool_support.get_provider", return_value=provider):
        result = await _execute(_context(repo, FakeRecipeSink(), model=RECIPE_NAME))
    assert not result.success
    assert result.metadata[FAILURE_KIND_KEY] == FailureKind.TOOL_ISOLATION.value
    assert f"dedupe: {COMBS[0]}" in (result.error or "")
    assert scripted.calls == []


@pytest.mark.asyncio
async def test_x2_recipe_writes_the_shared_review_structure(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Interface parity with ``sq review slice --model haiku-xhigh-x2`` (slice 435, Task 16)."""
    from tests.recipes import x2_support

    scripted = ScriptedReviewCall(x2_support.x2_script())
    monkeypatch.setattr(recipe_review, "run_review_with_profile", scripted)
    x2_support.write_documents(repo)
    monkeypatch.chdir(repo)  # a slice review saves under the process's working directory
    context = _context(repo, FakeRecipeSink(), model=x2_support.X2, template="slice", slice="100")
    context.params.pop("diff")
    with patch(
        "squadron.pipeline.actions.review.resolve_slice_info", return_value=x2_support.SLICE_INFO
    ):
        result = await _execute(context)
    assert result.success, result.error
    text = _read_review(result, repo)
    assert x2_support.recipe_rows(text) == x2_support.RECIPE_ROWS
    assert x2_support.finding_titles(text) == x2_support.FINDING_TITLES


# --- 954 D2, D3: round_scope: changes on a recipe review ----------------------------


@pytest.mark.parametrize("scope", ["changes", None])
@pytest.mark.asyncio
async def test_round_scope_moves_a_recipe_review_s_outside_finding_before_the_save(
    repo: Path, monkeypatch: pytest.MonkeyPatch, scope: str | None
) -> None:
    add_untouched_file(repo)
    both = comb(("F1", "KEEP"), ("F2", "KEEP"))
    scripted = _scripted(
        monkeypatch,
        **{
            "rev-a": [review_result([inside_finding("a1"), inside_finding("a2")])],
            "rev-b": [review_result([outside_finding()], Verdict.FAIL)],
            "comb-1": [both],
            "comb-2": [both],
        },
    )
    sink = FakeRecipeSink()
    params = {"model": RECIPE_NAME, **({"round_scope": scope} if scope else {})}
    result = await _execute(_context(repo, sink, **params))

    assert result.success and scripted.calls
    text = _read_review(result, repo)
    findings = [cast(dict[str, object], f) for f in result.findings]
    if scope is None:
        assert len(findings) == 3
        assert result.verdict == Verdict.FAIL.value
        assert "## Outside the change" not in text
        return
    assert [f["summary"] for f in findings] == ["a1", "a2"]
    assert [f[FINDING_REVIEWERS] for f in findings] == [("rev-a",), ("rev-a",)]
    assert result.verdict == Verdict.CONCERNS.value
    assert "## Outside the change" in text
    assert "**Verdict:** CONCERNS" in text


# --- 954 D5, D6: a later round on a recipe review -----------------------------------


@pytest.mark.asyncio
async def test_a_later_recipe_round_carries_the_open_finding_and_keeps_both_reviewers(
    later_repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    carried = {**earlier_finding("F001", "src/app.py:2"), FINDING_REVIEWERS: ["earlier-rev"]}
    earlier = ActionResult(
        success=True,
        action_type=ActionType.REVIEW,
        outputs={},
        findings=[carried],
        metadata={"template": "code", RANGE_END_KEY: git(later_repo, "rev-parse", "HEAD~1")},
    )
    scripted = _scripted(
        monkeypatch,
        **{
            # A different category from the carried finding's, so it is not read as a repeat.
            "rev-a": [review_result([replace(inside_finding("a1"), category="security-hygiene")])],
            "rev-b": [review_result([], Verdict.PASS)],
        },
    )
    sink = FakeRecipeSink()
    context = _context(later_repo, sink, model=RECIPE_NAME, round_scope="changes", diff=WHOLE_RANGE)
    context = replace(context, iteration=1, prior_outputs={"review": earlier})
    judge = AsyncMock(return_value=JudgeLegResult(usage=_JUDGE_USAGE))
    with patch("squadron.pipeline.actions.review_open_check.judge_residue", judge):
        result = await _execute(context)

    assert result.success, result.error
    assert scripted.calls
    findings = [cast(dict[str, object], f) for f in result.findings]
    assert [f["summary"] for f in findings] == ["summary of F001", "a1"]
    assert [f[FINDING_REVIEWERS] for f in findings] == [("earlier-rev",), ("rev-a",)]
    text = _read_review(result, later_repo)
    assert "## Earlier findings" in text
    # The judge's spend joins the recipe's in the step's one record.
    record = UsageRecord.from_dict(cast(dict[str, object], result.metadata[USAGE_KEY]))
    assert record.cost_usd is not None
    assert _JUDGE_COST <= record.cost_usd < _JUDGE_COST + 1
    assert result.metadata[RANGE_END_KEY] == git(later_repo, "rev-parse", "HEAD")


@pytest.mark.asyncio
async def test_a_later_recipe_round_with_no_reviewable_file_runs_no_stage_and_carries_reviewers(
    later_repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    carried = {**earlier_finding("F001", "src/app.py:2"), FINDING_REVIEWERS: ["earlier-rev"]}
    earlier = ActionResult(
        success=True,
        action_type=ActionType.REVIEW,
        outputs={},
        findings=[carried],
        metadata={"template": "code", RANGE_END_KEY: git(later_repo, "rev-parse", "HEAD")},
    )
    scripted = _scripted(monkeypatch)
    context = _context(
        later_repo, FakeRecipeSink(), model=RECIPE_NAME, round_scope="changes", diff=WHOLE_RANGE
    )
    context = replace(context, iteration=1, prior_outputs={"review": earlier})
    judge = AsyncMock(return_value=JudgeLegResult(usage=_JUDGE_USAGE))
    with patch("squadron.pipeline.actions.review_open_check.judge_residue", judge):
        result = await _execute(context)

    assert result.success, result.error
    # The recipe file the fixture adds is an uncommitted change, so the judge is asked.
    assert scripted.calls == []
    findings = [cast(dict[str, object], f) for f in result.findings]
    assert [f[FINDING_REVIEWERS] for f in findings] == [("earlier-rev",)]
    assert result.verdict == Verdict.CONCERNS.value
    assert "## Earlier findings" in _read_review(result, later_repo)
