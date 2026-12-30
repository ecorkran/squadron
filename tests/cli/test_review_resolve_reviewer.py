"""Tests for ``resolve_reviewer()``: who runs a review, before any call (484 D2)."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import pytest

from squadron.cli.background.start_failure import StartFailure
from squadron.cli.commands.review import (
    ResolvedReviewer,
    SingleModel,
    code_review_model,
    resolve_reviewer,
)
from squadron.config.manager import set_config
from squadron.core.models import Effort
from squadron.models.aliases import model_effort, resolve_model_alias
from squadron.pipeline.start_failure_kind import StartFailureKind
from squadron.providers.base import ProfileName
from squadron.recipes.model_ref import RecipeRef
from squadron.recipes.recipe_search import PROJECT_RECIPES_DIR
from squadron.review.default_reviewer import CODE_REVIEW_MODEL, CODE_REVIEW_RECIPE
from squadron.review.templates import ReviewTemplate, get_template, load_all_templates


def _template(name: str) -> ReviewTemplate:
    load_all_templates()
    template = get_template(name)
    assert template is not None
    return template


def _resolve(
    directory: Path,
    model: str | None = None,
    profile: str | None = None,
    *,
    template_name: str = "code",
    has_diff: bool = True,
) -> ResolvedReviewer:
    return resolve_reviewer(
        template_name,
        _template(template_name),
        model_flag=model,
        profile_flag=profile,
        recipe_dir=directory,
        has_diff=has_diff,
    )


def test_an_alias(tmp_path: Path) -> None:
    reviewer = _resolve(tmp_path, "haiku-xhigh")
    model, profile = resolve_model_alias("haiku-xhigh")
    assert isinstance(reviewer.runs, SingleModel)
    assert reviewer.name == "haiku-xhigh"
    assert (reviewer.runs.model, reviewer.runs.profile) == (model, profile)
    assert reviewer.runs.effort is model_effort("haiku-xhigh") is Effort.xhigh
    assert reviewer.runs.allows_tools
    assert reviewer.profiles == (("haiku-xhigh", profile),)


def test_a_literal_id_with_a_profile(tmp_path: Path) -> None:
    reviewer = _resolve(tmp_path, "vendor/some-model", ProfileName.OPENROUTER)
    assert isinstance(reviewer.runs, SingleModel)
    assert reviewer.runs.model == reviewer.name == "vendor/some-model"
    assert reviewer.profiles == (("vendor/some-model", ProfileName.OPENROUTER),)


def test_a_literal_id_without_a_profile_is_refused(tmp_path: Path) -> None:
    with pytest.raises(StartFailure) as raised:
        _resolve(tmp_path, "vendor/some-model")
    assert raised.value.kind is StartFailureKind.CLASSIFICATION_FAILED


def test_a_recipe_with_members_of_two_providers(tmp_path: Path) -> None:
    recipes = tmp_path / PROJECT_RECIPES_DIR
    recipes.mkdir(parents=True)
    (recipes / "mixed.yaml").write_text(
        "name: mixed\nreviewers: [haiku-xhigh, gpt54]\ncombs: [gpt54]\n"
    )
    reviewer = _resolve(tmp_path, "mixed")
    assert isinstance(reviewer.runs, RecipeRef)
    assert reviewer.name == "mixed"
    # `gpt54` has two roles and signs in once.
    assert reviewer.profiles == (("haiku-xhigh", ProfileName.SDK), ("gpt54", ProfileName.OPENAI))


def test_the_recipe_needs_the_diff_it_is_told_of(tmp_path: Path) -> None:
    recipes = tmp_path / PROJECT_RECIPES_DIR
    recipes.mkdir(parents=True)
    (recipes / "combed.yaml").write_text("name: combed\nreviewers: [haiku]\ncombs: [haiku]\n")
    assert isinstance(_resolve(tmp_path, "combed").runs, RecipeRef)
    with pytest.raises(StartFailure):
        _resolve(tmp_path, "combed", has_diff=False)


def test_no_model_at_all(tmp_path: Path) -> None:
    reviewer = resolve_reviewer(
        "slice",
        replace(_template("slice"), model=None, profile=None),
        model_flag=None,
        profile_flag=None,
        recipe_dir=tmp_path,
        has_diff=False,
    )
    assert reviewer.name is None
    assert reviewer.runs == SingleModel(None, ProfileName.SDK, True, None, None)
    assert reviewer.profiles == ((None, ProfileName.SDK),)


def test_the_config_names_the_model_of_a_template(tmp_path: Path) -> None:
    set_config("default_model_slice", "gpt54")
    reviewer = _resolve(tmp_path, template_name="slice", has_diff=False)
    assert reviewer.profiles == (("gpt54", ProfileName.OPENAI),)


@pytest.mark.parametrize(
    ("recipe_can_run", "name"), [(True, CODE_REVIEW_RECIPE), (False, CODE_REVIEW_MODEL)]
)
def test_the_default_of_a_code_review(tmp_path: Path, recipe_can_run: bool, name: str) -> None:
    reviewer = _resolve(tmp_path, code_review_model(None, recipe_can_run=recipe_can_run))
    assert reviewer.name == name
    assert isinstance(reviewer.runs, RecipeRef) is recipe_can_run
    assert reviewer.profiles == ((CODE_REVIEW_MODEL, ProfileName.SDK),)
