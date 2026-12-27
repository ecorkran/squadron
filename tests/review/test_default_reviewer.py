"""Code review has one default reviewer, on every path that runs one."""

from __future__ import annotations

import pytest
import yaml

from squadron.data import data_dir
from squadron.models.aliases import load_builtin_aliases
from squadron.review.default_reviewer import (
    CODE_REVIEW_MODEL,
    CODE_REVIEW_RECIPE,
    PR_JUDGE_MODEL,
    default_reviewer,
)
from squadron.review.templates import load_template


def _template(name: str):  # type: ignore[no-untyped-def]
    return load_template(data_dir() / "templates" / f"{name}.yaml")


def test_the_recipe_and_the_model_that_stands_in_for_it_are_the_same_reviewer() -> None:
    recipe = yaml.safe_load((data_dir() / "recipes" / f"{CODE_REVIEW_RECIPE}.yaml").read_text())
    assert recipe["reviewers"] == [CODE_REVIEW_MODEL]


@pytest.mark.parametrize(
    ("recipe_can_run", "expected"), [(True, CODE_REVIEW_RECIPE), (False, CODE_REVIEW_MODEL)]
)
def test_code_review_never_defaults_to_the_template_model(recipe_can_run: bool, expected: str) -> None:
    assert default_reviewer(_template("code"), recipe_can_run=recipe_can_run) == expected


@pytest.mark.parametrize("name", ["slice", "tasks", "arch"])
def test_document_reviews_keep_their_template_model(name: str) -> None:
    template = _template(name)
    assert default_reviewer(template, recipe_can_run=True) == template.model


def test_the_judges_default_is_a_model_that_reads_code_at_its_own_effort() -> None:
    """The measurement of the sort (390) holds for this alias as it is."""
    alias = load_builtin_aliases()[PR_JUDGE_MODEL]

    assert alias.get("tool_use", True)
    assert "effort" not in alias
    assert not (data_dir() / "recipes" / f"{PR_JUDGE_MODEL}.yaml").exists()
