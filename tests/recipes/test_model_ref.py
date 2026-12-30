"""Classifying a review model name as alias or recipe, and the recipe refusals (slice 434, D2)."""

from __future__ import annotations

from pathlib import Path

import pytest

from squadron.core.models import Effort
from squadron.models import aliases
from squadron.models.aliases import ModelAlias
from squadron.recipes.model_ref import (
    AliasRef,
    RecipeRef,
    ReviewModelError,
    classify_review_model,
    missing_key_reason,
    resolve_review_model_ref,
    unusable_alias_reason,
    validate_recipe_review,
)
from squadron.recipes.recipe_search import production_recipe_dirs
from squadron.recipes.stage_config import builtin_template

REPO_ROOT = Path(__file__).resolve().parents[2]
#: The real alias loaders, kept before the autouse fixture patches them.
REAL_BUILTIN_ALIASES = aliases.load_builtin_aliases
REAL_USER_ALIASES = aliases.load_user_aliases
TEST_ALIASES: dict[str, ModelAlias] = {
    "rev-a": {"profile": "openrouter", "model": "vendor/a"},
    "rev-b": {"profile": "openrouter", "model": "vendor/b"},
    "comb-1": {"profile": "openrouter", "model": "vendor/c"},
}


@pytest.fixture(autouse=True)
def test_aliases(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(aliases, "load_builtin_aliases", lambda: dict(TEST_ALIASES))
    monkeypatch.setattr(aliases, "load_user_aliases", lambda: {})


def _write(directory: Path, name: str, body: str) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{name}.yaml"
    path.write_text(f"name: {name}\n{body}", encoding="utf-8")
    return path


@pytest.fixture
def dirs(tmp_path: Path) -> list[Path]:
    project = tmp_path / "project"
    _write(project, "duo", "reviewers: [rev-a, rev-b]\ncombs: [comb-1]\n")
    _write(project, "fan", "reviewers: [rev-a, rev-b]\n")
    _write(project, "pooled", "reviewers: [rev-a, rev-b]\npool: true\n")
    _write(project, "ghost", "reviewers: [rev-a]\ncombs: [no-such-comb]\n")
    _write(project, "rev-b", "reviewers: [rev-a]\n")
    return [project, tmp_path / "shipped"]


def _ref(name: str, dirs: list[Path]) -> RecipeRef:
    ref = classify_review_model(name, profile_source=False, search_dirs=dirs)
    assert isinstance(ref, RecipeRef)
    return ref


def test_alias_classifies_as_alias_ref(dirs: list[Path]) -> None:
    assert classify_review_model("rev-a", profile_source=False, search_dirs=dirs) == AliasRef("rev-a")


def test_literal_model_id_with_profile_source_is_alias_ref(dirs: list[Path]) -> None:
    ref = classify_review_model("vendor/unlisted", profile_source=True, search_dirs=dirs)
    assert ref == AliasRef("vendor/unlisted")


def test_recipe_classifies_as_recipe_ref(dirs: list[Path]) -> None:
    ref = _ref("duo", dirs)
    assert ref.recipe.reviewers == ("rev-a", "rev-b") and ref.path == dirs[0] / "duo.yaml"


def test_name_that_is_both_raises_the_collision_message(dirs: list[Path]) -> None:
    with pytest.raises(ReviewModelError, match="'rev-b' is a model alias and a recipe"):
        classify_review_model("rev-b", profile_source=False, search_dirs=dirs)


def test_name_that_is_neither_lists_close_aliases_and_recipes(dirs: list[Path]) -> None:
    with pytest.raises(ReviewModelError) as raised:
        classify_review_model("rev-c", profile_source=False, search_dirs=dirs)
    message = str(raised.value)
    assert "unknown model alias 'rev-c'" in message and "rev-a" in message
    assert "Known recipes: duo, fan, ghost, pooled, rev-b." in message


@pytest.mark.parametrize(
    ("name", "template", "has_diff", "profile", "no_tools", "member"),
    [
        ("ghost", "code", True, None, False, "no-such-comb"),
        ("pooled", "code", True, None, False, "pool: true"),
        ("fan", "judge-slice-vs-arch", True, None, False, "judge template"),
        ("duo", "slice", False, None, False, "comb-1"),
        ("fan", "code", True, "openrouter", False, "openrouter"),
        ("fan", "code", True, None, True, "tool-less review"),
    ],
)
def test_each_refusal_names_the_recipe_and_member(
    dirs: list[Path],
    name: str,
    template: str,
    has_diff: bool,
    profile: str | None,
    no_tools: bool,
    member: str,
) -> None:
    with pytest.raises(ReviewModelError) as raised:
        resolve_review_model_ref(
            name,
            profile_source=False,
            search_dirs=dirs,
            template=builtin_template(template),
            has_diff=has_diff,
            explicit_profile=profile,
            no_tools=no_tools,
        )
    assert f"recipe '{name}'" in str(raised.value) and member in str(raised.value)


def test_valid_recipe_passes(dirs: list[Path]) -> None:
    validate_recipe_review(
        _ref("duo", dirs),
        template=builtin_template("code"),
        has_diff=True,
        explicit_profile=None,
        no_tools=False,
    )
    validate_recipe_review(
        _ref("fan", dirs),
        template=builtin_template("slice"),
        has_diff=False,
        explicit_profile=None,
        no_tools=False,
    )


def test_without_a_template_only_members_are_checked(dirs: list[Path]) -> None:
    ref = resolve_review_model_ref(
        "pooled",
        profile_source=False,
        search_dirs=dirs,
        template=None,
        has_diff=False,
        explicit_profile=None,
        no_tools=False,
    )
    assert isinstance(ref, RecipeRef)
    with pytest.raises(ReviewModelError, match="no-such-comb"):
        resolve_review_model_ref(
            "ghost",
            profile_source=False,
            search_dirs=dirs,
            template=None,
            has_diff=False,
            explicit_profile=None,
            no_tools=False,
        )


def test_haiku_xhigh_is_an_alias_in_squadrons_own_checkout(monkeypatch: pytest.MonkeyPatch) -> None:
    # Only this test's alias patch is replaced, by the loaders captured at import.
    monkeypatch.setattr(aliases, "load_builtin_aliases", REAL_BUILTIN_ALIASES)
    monkeypatch.setattr(aliases, "load_user_aliases", REAL_USER_ALIASES)
    ref = classify_review_model(
        "haiku-xhigh", profile_source=False, search_dirs=production_recipe_dirs(REPO_ROOT)
    )
    assert ref == AliasRef("haiku-xhigh")


@pytest.fixture
def option_dirs(tmp_path: Path) -> list[Path]:
    project = tmp_path / "options"
    _write(project, "filtered", "reviewers: [rev-a]\nkeep_categories: [correctness]\n")
    _write(
        project, "linepass", "reviewers: [rev-a, rev-b]\nreviewer_options:\n  rev-b: {tools: false}\n"
    )
    return [project]


def _validate(name: str, dirs: list[Path], template: str, *, has_diff: bool) -> None:
    validate_recipe_review(
        _ref(name, dirs),
        template=builtin_template(template),
        has_diff=has_diff,
        explicit_profile=None,
        no_tools=False,
    )


@pytest.mark.parametrize("template", ["slice", "tasks", "arch", "code"])
@pytest.mark.parametrize("name", ["filtered", "linepass"])
def test_filter_and_no_tools_reviewer_are_refused_without_a_diff(
    option_dirs: list[Path], name: str, template: str
) -> None:
    with pytest.raises(ReviewModelError) as raised:
        _validate(name, option_dirs, template, has_diff=False)
    message = str(raised.value)
    assert f"recipe '{name}'" in message and f"template '{template}'" in message


def test_code_review_with_a_diff_passes_the_option_refusals(option_dirs: list[Path]) -> None:
    _validate("filtered", option_dirs, "code", has_diff=True)
    _validate("linepass", option_dirs, "code", has_diff=True)


# --- Slice 953: verifier refusals ---------------------------------------------------------

VERIFIER_ALIASES: dict[str, ModelAlias] = {
    "ver-1": {"profile": "openrouter", "model": "vendor/v"},
    "ver-blind": {"profile": "openrouter", "model": "vendor/w", "tool_use": False},
    "ver-sdk": {"profile": "sdk", "model": "vendor/s"},
    "ver-lost": {"profile": "no-such-profile", "model": "vendor/l"},
}
KEY_VARIABLE = "OPENROUTER_API_KEY"


def _verified(tmp_path: Path, verifier: str, monkeypatch: pytest.MonkeyPatch) -> list[Path]:
    registry = {**TEST_ALIASES, **VERIFIER_ALIASES}
    monkeypatch.setattr(aliases, "load_builtin_aliases", lambda: dict(registry))
    project = tmp_path / "verified"
    _write(project, "checked", f"reviewers: [rev-a]\nverifiers: [{verifier}]\n")
    return [project]


@pytest.mark.parametrize("has_template", [True, False])
def test_unknown_verifier_alias_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, has_template: bool
) -> None:
    dirs = _verified(tmp_path, "ver-ghost", monkeypatch)

    with pytest.raises(ReviewModelError, match="recipe 'checked': verifier 'ver-ghost'"):
        resolve_review_model_ref(
            "checked",
            profile_source=False,
            search_dirs=dirs,
            template=builtin_template("code") if has_template else None,
            has_diff=has_template,
            explicit_profile=None,
            no_tools=False,
        )


@pytest.mark.parametrize(
    ("verifier", "has_diff", "reason"),
    [
        ("ver-1", False, "verifier 'ver-1' needs a diff"),
        ("ver-blind", True, "verifier 'ver-blind' has tool_use = false"),
        ("ver-lost", True, "verifier 'ver-lost': Profile 'no-such-profile' not found"),
    ],
)
def test_a_verifier_that_cannot_work_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, verifier: str, has_diff: bool, reason: str
) -> None:
    dirs = _verified(tmp_path, verifier, monkeypatch)
    monkeypatch.setenv(KEY_VARIABLE, "key")

    with pytest.raises(ReviewModelError, match=reason):
        _validate("checked", dirs, "code", has_diff=has_diff)


@pytest.mark.parametrize("value", [None, ""], ids=["unset", "empty"])
def test_a_verifier_without_its_own_key_is_refused_despite_the_openai_key(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, value: str | None
) -> None:
    dirs = _verified(tmp_path, "ver-1", monkeypatch)
    monkeypatch.setenv("OPENAI_API_KEY", "fallback")
    if value is None:
        monkeypatch.delenv(KEY_VARIABLE, raising=False)
    else:
        monkeypatch.setenv(KEY_VARIABLE, value)

    with pytest.raises(ReviewModelError, match=f"verifier 'ver-1' needs {KEY_VARIABLE}"):
        _validate("checked", dirs, "code", has_diff=True)


def test_a_verifier_with_its_key_passes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    dirs = _verified(tmp_path, "ver-1", monkeypatch)
    monkeypatch.setenv(KEY_VARIABLE, "key")

    _validate("checked", dirs, "code", has_diff=True)


def test_a_verifier_on_a_profile_with_no_key_variable_passes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    dirs = _verified(tmp_path, "ver-sdk", monkeypatch)
    monkeypatch.delenv(KEY_VARIABLE, raising=False)

    _validate("checked", dirs, "code", has_diff=True)


# --- Slice 389: the shared alias check, as the PR judge uses it ----------------------------


@pytest.mark.parametrize(
    ("alias", "reason"),
    [
        ("ver-blind", "judge 'ver-blind' has tool_use = false"),
        ("ver-ghost", "judge 'ver-ghost' has no provider profile"),
        ("ver-lost", "judge 'ver-lost': Profile 'no-such-profile' not found"),
    ],
)
def test_an_alias_that_cannot_judge_gets_a_reason_naming_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, alias: str, reason: str
) -> None:
    _verified(tmp_path, "ver-1", monkeypatch)
    monkeypatch.setenv(KEY_VARIABLE, "key")

    assert str(unusable_alias_reason("judge", alias)).startswith(reason)


@pytest.mark.parametrize("value", [None, ""], ids=["unset", "empty"])
def test_a_judge_without_its_key_is_told_the_variable(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, value: str | None
) -> None:
    _verified(tmp_path, "ver-1", monkeypatch)
    if value is None:
        monkeypatch.delenv(KEY_VARIABLE, raising=False)
    else:
        monkeypatch.setenv(KEY_VARIABLE, value)

    assert missing_key_reason("judge", "ver-1") == (
        f"judge 'ver-1' needs {KEY_VARIABLE}, which is unset or empty"
    )


@pytest.mark.parametrize("alias", ["ver-1", "ver-sdk"])
def test_a_usable_judge_alias_has_no_reason(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, alias: str
) -> None:
    """``ver-sdk`` is on a profile with no key variable."""
    _verified(tmp_path, "ver-1", monkeypatch)
    if alias == "ver-1":
        monkeypatch.setenv(KEY_VARIABLE, "key")
    else:
        monkeypatch.delenv(KEY_VARIABLE, raising=False)

    assert unusable_alias_reason("judge", alias) is None
    assert missing_key_reason("judge", alias) is None


# --- An effort asked for in this review (slice 958 D5) ------------------------------------


def _shipped_ref(name: str, effort: Effort | None, template: str | None = "code") -> object:
    return resolve_review_model_ref(
        name,
        profile_source=False,
        search_dirs=production_recipe_dirs(REPO_ROOT),
        template=None if template is None else builtin_template(template),
        has_diff=True,
        explicit_profile=None,
        no_tools=False,
        effort=effort,
    )


@pytest.mark.parametrize("template", ["code", None])
def test_an_effort_one_reviewer_does_not_take_refuses_the_recipe(
    monkeypatch: pytest.MonkeyPatch, template: str | None
) -> None:
    monkeypatch.setattr(aliases, "load_builtin_aliases", REAL_BUILTIN_ALIASES)
    with pytest.raises(ReviewModelError, match="does not take effort 'medium'") as raised:
        _shipped_ref("ember-deepseek", Effort.medium, template)
    message = str(raised.value)
    assert "recipe 'ember-deepseek': reviewer deepseek4-flash" in message
    assert not isinstance(raised.value, aliases.EffortRefusedError)


@pytest.mark.parametrize("effort", [Effort.low, None])
def test_the_ref_carries_the_asked_effort(
    monkeypatch: pytest.MonkeyPatch, effort: Effort | None
) -> None:
    monkeypatch.setattr(aliases, "load_builtin_aliases", REAL_BUILTIN_ALIASES)
    ref = _shipped_ref("ember-deepseek", effort)
    assert isinstance(ref, RecipeRef)
    assert ref.reviewer_effort is effort


def test_combs_are_not_checked_against_the_asked_effort(
    dirs: list[Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    """``comb-1`` has no ``effort_levels``; only the reviewers get the level."""
    reviewers: dict[str, ModelAlias] = {
        name: {**TEST_ALIASES[name], "effort_levels": (Effort.low,)} for name in ("rev-a", "rev-b")
    }
    monkeypatch.setattr(aliases, "load_builtin_aliases", lambda: {**TEST_ALIASES, **reviewers})
    ref = resolve_review_model_ref(
        "duo",
        profile_source=False,
        search_dirs=dirs,
        template=builtin_template("code"),
        has_diff=True,
        explicit_profile=None,
        no_tools=False,
        effort=Effort.low,
    )
    assert isinstance(ref, RecipeRef)
