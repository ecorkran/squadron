"""Where ``sq benchmark recall`` looks for a recipe named without a path (slice 430 D2, 434 D1)."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

from squadron.benchmark.recall.refusal import RecallRefusal
from squadron.recipes.recipe import MAX_REPEAT, Recipe
from squadron.recipes.recipe_search import load_recipes, shipped_recipes_dir

#: The benchmark's reference recipes, relative to the repository root.
RECIPES_DIR = Path("project-documents/user/reference/review-recall-recipes")
#: Slice 435 D9: stored single-run outputs cannot score a repeated reviewer. Slice 953 D9:
#: ``verifiers`` needs the dedupe groups, which the benchmark does not have. Slice 957 D2:
#: a ``command`` reviewer runs through the recipe runner, which the benchmark does not use.
REPEAT_DEDUPE_REFUSAL = (
    "recipe {recipe!r} sets {key}; the case-set benchmark cannot run or score it "
    "(use `sq benchmark recall report --real-work` for its reviews)"
)


def benchmark_recipe_dirs(repo_root: Path) -> list[Path]:
    """Benchmark search order: the reference recipes, then the shipped ones."""
    return [repo_root / RECIPES_DIR, shipped_recipes_dir()]


def _refused_key(recipe: Recipe) -> str | None:
    if recipe.verifiers is not None:
        return "verifiers"
    command = next((c for c in map(recipe.command, recipe.reviewers) if c is not None), None)
    if command is not None:
        return f"command: {command}"
    if all(recipe.repeats(reviewer) < MAX_REPEAT for reviewer in recipe.reviewers):
        return None
    return "dedupe" if recipe.dedupe is not None else f"repeat: {MAX_REPEAT}"


def load_benchmark_recipes(refs: Sequence[str], repo_root: Path) -> list[Recipe]:
    """The case-set benchmark's recipes; one with ``verifiers``, ``command`` or
    ``repeat: 2`` is refused.

    A two-reviewer recipe is scored without its ``dedupe``: merging drops no finding, so
    what the recipe found is what its reviewers found, and their stored outputs still score.
    """
    recipes = load_recipes(refs, benchmark_recipe_dirs(repo_root))
    for recipe in recipes:
        key = _refused_key(recipe)
        if key is not None:
            raise RecallRefusal(REPEAT_DEDUPE_REFUSAL.format(recipe=recipe.name, key=key))
    return [recipe.model_copy(update={"dedupe": None}) for recipe in recipes]
