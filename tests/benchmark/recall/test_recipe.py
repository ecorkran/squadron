"""Recall recipes and the committed recipe files (slice 430, D2, D11)."""

from __future__ import annotations

from pathlib import Path

import pytest

from squadron.benchmark.recall.recipe_dirs import benchmark_recipe_dirs, load_benchmark_recipes
from squadron.core.finding_categories import ReviewCategory
from squadron.metrology.recall_run_models import StageKind
from squadron.recipes.recipe import (
    RecipeError,
    RequiredStage,
    load_recipe,
    required_stages,
)
from squadron.recipes.recipe_search import resolve_recipe, shipped_recipes_dir

REPO_ROOT = Path(__file__).resolve().parents[3]
RECIPES_DIR = REPO_ROOT / "project-documents" / "user" / "reference" / "review-recall-recipes"
SHIPPED_DIR = shipped_recipes_dir()
COMMITTED = {
    "haiku-xhigh",
    "sol",
    "sonnet-high",
    "sonnet",
    "luna",
    "haiku-sol-pool",
    "haiku-mimo-opus",
    "haiku-opus",
    # Shipped until #389; kept here to reproduce stored benchmark results.
    "haiku-sol-opus",
    "haiku-sol-luna-opus",
    "haiku-solr-luna-opus",
}
SHIPPED = {
    "haiku-sol-luna",
    "haiku-solr-luna",
    "sonnet-high-behavior",
    "haiku-line-pass",
    "haiku-line-pass-verified",
    "haiku-xhigh-x2",
    "ember-deepseek",
    "sonnet-ember",
    "claude-code-review",
}
MARTIAN_RULES = (
    REPO_ROOT / "project-documents/user/reference/review-recall-results/20261122-martian"
    / "rules-line-pass.md"
)  # fmt: skip
#: The comb no shipped recipe may use: it dropped a third of the real findings (#389).
REMOVED_COMB = "opus-high"


def _write(tmp_path: Path, text: str, stem: str = "r") -> Path:
    path = tmp_path / f"{stem}.yaml"
    path.write_text(text, encoding="utf-8")
    return path


@pytest.mark.parametrize(
    ("text", "reason"),
    [
        ("name: r\nreviewers: []\n", "at least one reviewer"),
        ("name: r\nreviewers: [sol]\npool: true\n", "at least two reviewers"),
        ("name: r\nreviewers: [sol, sol]\n", "duplicate reviewers"),
        ("name: r\nreviewers: [sol]\nextra: 1\n", "Extra inputs"),
        ("- not a mapping\n", "not a YAML mapping"),
        ("name: [unclosed\n", "unreadable"),
    ],
)
def test_loader_refusals(tmp_path: Path, text: str, reason: str) -> None:
    with pytest.raises(RecipeError, match=reason):
        load_recipe(_write(tmp_path, text))


def test_single_reviewer_defaults(tmp_path: Path) -> None:
    recipe = load_recipe(_write(tmp_path, "name: sol\nreviewers: [sol]\n", "sol"))
    assert (recipe.pool, recipe.combs) == (False, ())
    assert required_stages(recipe) == (RequiredStage(StageKind.REVIEW, "sol", ()),)


def test_fan_out_with_two_stage_comb_expands_per_reviewer(tmp_path: Path) -> None:
    text = "name: r\nreviewers: [haiku-xhigh, sol]\ncombs: [luna-r, opus-high]\n"
    stages = required_stages(load_recipe(_write(tmp_path, text)))
    expected = [
        RequiredStage(StageKind.REVIEW, reviewer, chain)
        if not chain
        else RequiredStage(StageKind.COMB, reviewer, chain)
        for reviewer in ("haiku-xhigh", "sol")
        for chain in ((), ("luna-r",), ("luna-r", "opus-high"))
    ]
    assert list(stages) == expected


@pytest.mark.parametrize(
    ("options", "extra", "key"),
    [
        ("{repeat: 0}", "", "repeat"),
        ("{repeat: 3}", "", "repeat"),
        ("{repeat: true}", "", "repeat"),
        ('{repeat: "2"}', "", "repeat"),
        ("{repeat: 2}", "combs: [luna]\n", "repeat"),
        ("{tools: true}", "dedupe: haiku\n", "dedupe"),
        ("{repeat: 2}", "dedupe: ''\n", "dedupe"),
    ],
)
def test_repeat_and_dedupe_refusals_name_the_key(
    tmp_path: Path, options: str, extra: str, key: str
) -> None:
    text = f"name: r\nreviewers: [haiku-xhigh]\nreviewer_options:\n  haiku-xhigh: {options}\n{extra}"
    with pytest.raises(RecipeError, match=key):
        load_recipe(_write(tmp_path, text))


@pytest.mark.parametrize(
    "text",
    [
        "name: r\nreviewers: [haiku-xhigh, sol]\n"
        "reviewer_options:\n  sol: {repeat: 2}\ndedupe: haiku\n",
        "name: r\nreviewers: [haiku-xhigh]\ndedupe: haiku\n",
        "name: r\nreviewers: [haiku-xhigh, sol]\ncombs: [luna]\ndedupe: haiku\n",
        "name: r\nreviewers: [haiku-xhigh, sol]\npool: true\ndedupe: haiku\n",
    ],
    ids=["three runs", "one run", "combs", "pool"],
)
def test_dedupe_without_exactly_two_plain_runs_is_refused(tmp_path: Path, text: str) -> None:
    with pytest.raises(RecipeError, match="dedupe"):
        load_recipe(_write(tmp_path, text))


def test_repeat_and_dedupe_give_two_reviews_then_the_dedupe_stage(tmp_path: Path) -> None:
    text = "name: r\nreviewers: [haiku-xhigh]\nreviewer_options:\n  haiku-xhigh: {repeat: 2}\n"
    stages = required_stages(load_recipe(_write(tmp_path, text + "dedupe: haiku\n")))
    assert stages == (
        RequiredStage(StageKind.REVIEW, "haiku-xhigh", (), 1),
        RequiredStage(StageKind.REVIEW, "haiku-xhigh", (), 2),
        RequiredStage(StageKind.DEDUPE, "haiku", ()),
    )


def test_every_committed_recipe_loads() -> None:
    files = {path.stem: path for path in RECIPES_DIR.glob("*.yaml")}
    assert set(files) == COMMITTED
    for stem, path in files.items():
        assert load_recipe(path).name == stem


def test_shipped_recipes_have_no_opus_high_comb() -> None:
    """The opus-high comb dropped real findings; no shipped recipe ends in it (#389)."""
    shipped = {path.stem: load_recipe(path) for path in SHIPPED_DIR.glob("*.yaml")}
    assert set(shipped) == SHIPPED
    assert all(recipe.name == stem for stem, recipe in shipped.items())
    assert not [stem for stem, recipe in shipped.items() if REMOVED_COMB in recipe.combs]


def test_d11_recipe_is_fan_out_then_luna_r_then_opus_high() -> None:
    recipe = load_recipe(RECIPES_DIR / "haiku-sol-luna-opus.yaml")
    assert (recipe.reviewers, recipe.pool, recipe.combs) == (
        ("haiku-xhigh", "sol"),
        False,
        ("luna-r", "opus-high"),
    )


def test_recipe_name_resolves_to_committed_file() -> None:
    """A benchmark name is found in the reference directory, a shipped one after it."""
    dirs = benchmark_recipe_dirs(REPO_ROOT)
    assert resolve_recipe("haiku-sol-opus", dirs) == RECIPES_DIR / "haiku-sol-opus.yaml"
    assert resolve_recipe("haiku-sol-luna", dirs) == SHIPPED_DIR / "haiku-sol-luna.yaml"
    assert load_recipe(resolve_recipe("haiku-solr-luna-opus", dirs)).reviewers == (
        "haiku-xhigh",
        "sol-r",
    )
    assert load_recipe(resolve_recipe("haiku-solr-luna", dirs)).reviewers == ("haiku-xhigh", "sol-r")


def test_recipe_ref_with_path_or_suffix_is_used_as_given(tmp_path: Path) -> None:
    assert resolve_recipe("own.yaml", benchmark_recipe_dirs(REPO_ROOT)) == Path("own.yaml")
    assert resolve_recipe(str(tmp_path / "own"), benchmark_recipe_dirs(REPO_ROOT)) == tmp_path / "own"


def test_unknown_recipe_name_lists_known_names() -> None:
    # A shipped name (the comma keeps it from matching haiku-sol-luna-opus), then a benchmark one.
    known = "known: .*haiku-sol-luna, .*haiku-sol-opus"
    with pytest.raises(RecipeError, match=f"no recipe named 'nope'; {known}"):
        resolve_recipe("nope", benchmark_recipe_dirs(REPO_ROOT))


def test_shipped_rules_file_is_the_measured_one_byte_for_byte() -> None:
    shipped = SHIPPED_DIR / "line-pass.rules.md"
    assert shipped.read_bytes() == MARTIAN_RULES.read_bytes()


def test_haiku_line_pass_loads_from_the_shipped_directory_with_its_options() -> None:
    recipe = load_recipe(SHIPPED_DIR / "haiku-line-pass.yaml")
    assert recipe.reviewers == ("haiku-xhigh", "haiku")
    assert set(recipe.reviewer_options) == {"haiku"}
    options = recipe.reviewer_options["haiku"]
    assert options.tools is False and options.rules == "line-pass.rules.md"
    assert options.rules_content == MARTIAN_RULES.read_text(encoding="utf-8")
    assert recipe.keep_categories == (
        ReviewCategory.CORRECTNESS,
        ReviewCategory.SECURITY_HYGIENE,
        ReviewCategory.ERROR_HANDLING_OBSERVABILITY,
        ReviewCategory.CONSISTENCY_ROT,
        ReviewCategory.TYPE_CONTRACT_DEBT,
    )


def test_the_verified_recipe_is_haiku_line_pass_plus_its_verifiers() -> None:
    plain = load_recipe(SHIPPED_DIR / "haiku-line-pass.yaml")
    verified = load_recipe(SHIPPED_DIR / "haiku-line-pass-verified.yaml")
    assert verified.verifiers == ("sol-r", "opus-high")
    assert verified == plain.model_copy(
        update={"name": "haiku-line-pass-verified", "verifiers": verified.verifiers}
    )


def test_ember_deepseek_merges_and_filters_as_the_default_code_recipe_does() -> None:
    default = load_recipe(SHIPPED_DIR / "haiku-line-pass.yaml")
    pair = load_recipe(SHIPPED_DIR / "ember-deepseek.yaml")
    assert pair.reviewers == ("muse-ember", "deepseek4-flash")
    assert pair.dedupe == default.dedupe and pair.keep_categories == default.keep_categories


def test_sonnet_ember_adds_a_second_reviewer_to_the_default_code_recipe() -> None:
    default = load_recipe(SHIPPED_DIR / "sonnet-high-behavior.yaml")
    pair = load_recipe(SHIPPED_DIR / "sonnet-ember.yaml")
    assert pair == default.model_copy(
        update={
            "name": "sonnet-ember",
            "reviewers": (*default.reviewers, "muse-ember"),
            "dedupe": "haiku",
        }
    )


def test_the_benchmark_scores_haiku_line_pass_without_its_dedupe() -> None:
    shipped = load_recipe(SHIPPED_DIR / "haiku-line-pass.yaml")
    assert shipped.dedupe == "haiku"
    (scored,) = load_benchmark_recipes(["haiku-line-pass"], REPO_ROOT)
    assert scored == shipped.model_copy(update={"dedupe": None})


def test_shipped_x2_recipe_runs_haiku_xhigh_twice_then_dedupes() -> None:
    recipe = load_recipe(SHIPPED_DIR / "haiku-xhigh-x2.yaml")
    assert required_stages(recipe) == (
        RequiredStage(StageKind.REVIEW, "haiku-xhigh", (), 1),
        RequiredStage(StageKind.REVIEW, "haiku-xhigh", (), 2),
        RequiredStage(StageKind.DEDUPE, "haiku", ()),
    )
