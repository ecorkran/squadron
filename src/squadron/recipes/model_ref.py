"""One classification of a review model name: alias or recipe (slice 434, D2).

``classify_review_model`` decides which review path runs; callers ``match`` on the
returned type, never on the name. ``validate_recipe_review`` holds the recipe refusals,
called right after classification at each site, because the pre-run check and the review
execution know different inputs.
"""

from __future__ import annotations

import difflib
import os
from collections.abc import Sequence
from dataclasses import dataclass, replace
from pathlib import Path

from squadron.core.models import Effort
from squadron.models.aliases import (
    UnknownModelAliasError,
    effort_refusal,
    get_all_aliases,
    model_allows_tools,
    model_effort,
    require_known_model,
    resolve_model_alias,
)
from squadron.providers.base import ProviderType
from squadron.providers.profiles import get_profile
from squadron.recipes.recipe import Recipe, RecipeError
from squadron.recipes.recipe_search import find_recipe, known_recipe_names
from squadron.review.templates import BuiltinReviewTemplate, ReviewTemplate

_CLOSE_MATCHES = 3
#: The template input a comb needs: combs are written for a code change (D4).
DIFF_INPUT = "diff"
#: Refusals for a review with no diff input (437 D7); ``{template}`` is the template name.
KEEP_CATEGORIES_NO_DIFF = (
    "keep_categories is the code review's category filter and needs a diff; "
    "template '{template}' has no diff input here"
)
NO_TOOLS_REVIEWER_NO_DIFF = (
    "reviewer '{reviewer}' has tools: false and would get only the prompt; it needs a diff, "
    "and template '{template}' has no diff input here"
)


class ReviewModelError(ValueError):
    """A review model name that cannot run: unknown, ambiguous, or a refused recipe."""


class MissingKeyError(ReviewModelError):
    """A recipe refused because the key variable of a member is unset."""


@dataclass(frozen=True)
class AliasRef:
    """A model alias, or a literal model id with a profile source: a single-model review."""

    name: str


@dataclass(frozen=True)
class RecipeRef:
    """A recipe found by the production search: a recipe review."""

    recipe: Recipe
    path: Path
    #: The level asked for in this review: every reviewer gets it, no other stage does
    #: (slice 958 D5). ``None`` leaves each reviewer its alias's own.
    reviewer_effort: Effort | None = None


ReviewModelRef = AliasRef | RecipeRef


def _is_known_model(name: str) -> bool:
    aliases = get_all_aliases()
    return name in aliases or any(alias["model"] == name for alias in aliases.values())


def _unknown_message(name: str, search_dirs: Sequence[Path]) -> str:
    close = difflib.get_close_matches(name, list(get_all_aliases()), n=_CLOSE_MATCHES)
    recipes = ", ".join(known_recipe_names(search_dirs)) or "none"
    return f"{UnknownModelAliasError(name, close)} Known recipes: {recipes}."


def classify_review_model(
    name: str, *, profile_source: bool, search_dirs: Sequence[Path]
) -> ReviewModelRef:
    """``AliasRef`` for a known model (or a literal id with a profile source),
    ``RecipeRef`` for a recipe; a name that is both or neither raises ``ReviewModelError``."""
    try:
        found = find_recipe(name, search_dirs)
    except RecipeError as exc:
        raise ReviewModelError(f"recipe '{name}' cannot be loaded: {exc}") from exc
    known_model = _is_known_model(name)
    if found is not None and known_model:
        raise ReviewModelError(
            f"'{name}' is a model alias and a recipe ({found[1]}); rename the recipe"
        )
    if found is not None:
        return RecipeRef(recipe=found[0], path=found[1])
    try:
        require_known_model(name, profile_source=profile_source)
    except UnknownModelAliasError as exc:
        raise ReviewModelError(_unknown_message(name, search_dirs)) from exc
    return AliasRef(name)


def template_takes_diff(template: ReviewTemplate) -> bool:
    """Whether *template* declares a ``diff`` input (required or optional)."""
    return any(i.name == DIFF_INPUT for i in (*template.required_inputs, *template.optional_inputs))


def _refuse(recipe: Recipe, reason: str) -> ReviewModelError:
    return ReviewModelError(f"recipe '{recipe.name}': {reason}")


def check_recipe_members(recipe: Recipe, effort: Effort | None = None) -> None:
    """Every reviewer, comb, dedupe and verifier alias must pass ``require_known_model``, a
    command reviewer's must be able to run it, and every reviewer must take an asked
    *effort* (slice 958 D5); else raise naming it with its role."""
    roles: list[tuple[str, tuple[str, ...]]] = [("reviewer", recipe.reviewers), ("comb", recipe.combs)]
    if recipe.dedupe is not None:
        roles.append(("dedupe", (recipe.dedupe,)))
    roles.append(("verifier", recipe.verifiers or ()))
    for role, members in roles:
        for alias in members:
            try:
                require_known_model(alias, profile_source=False)
            except UnknownModelAliasError as exc:
                raise _refuse(recipe, f"{role} '{alias}': {exc}") from exc
    for reviewer in recipe.reviewers:
        command = recipe.command(reviewer)
        reason = None if command is None else _command_alias_reason(reviewer, command, effort)
        if reason is not None:
            raise _refuse(recipe, reason)
        if effort is not None and (refusal := effort_refusal(reviewer, effort)) is not None:
            raise _refuse(recipe, f"reviewer {refusal}")


def _command_alias_reason(reviewer: str, command: str, effort: Effort | None) -> str | None:
    """Why *reviewer*'s alias cannot run the Claude Code *command*, or ``None`` (957 D2).

    An asked *effort* is the level the command would run at, in place of the alias's."""
    runs = f"reviewer '{reviewer}' runs Claude Code's /{command}"
    _, profile_name = resolve_model_alias(reviewer)
    try:
        profile = get_profile(profile_name) if profile_name is not None else None
    except KeyError as exc:
        return f"{runs}: {exc.args[0]}"
    if profile is None or profile.provider != ProviderType.SDK:
        return f"{runs} and needs an alias on a Claude SDK profile, not '{profile_name}'"
    if not model_allows_tools(reviewer):
        return f"{runs}, which reads the diff with tools, but the alias has tool_use = false"
    if effort is Effort.none:
        return f"{runs} and needs an effort level; '{effort}' was asked for"
    if effort is None and model_effort(reviewer) in (None, Effort.none):
        return f"{runs} and needs an alias that sets an effort level, or a review that asks for one"
    return None


def _refuse_commands(
    recipe: Recipe, template: ReviewTemplate, has_diff: bool, caller_rules: bool
) -> None:
    """A command reviews a code diff and gets none of the caller's own rules (957 D2)."""
    for reviewer in recipe.reviewers:
        command = recipe.command(reviewer)
        if command is None:
            continue
        runs = f"reviewer '{reviewer}' runs Claude Code's /{command}"
        if template.name != BuiltinReviewTemplate.CODE:
            raise _refuse(recipe, f"{runs}, which reviews code; template '{template.name}' is refused")
        if not has_diff:
            raise _refuse(recipe, f"{runs}, which needs a diff; this review has none")
        if caller_rules:
            raise _refuse(
                recipe,
                f"{runs}, which would not get the rules given for this review "
                "(--rules, --rules-dir, default_rules or a step's rules_content)",
            )


def _refuse_without_diff_inputs(recipe: Recipe, template: ReviewTemplate, has_diff: bool) -> None:
    """The filter and a no-tools reviewer only make sense on a review that has a diff (D7)."""
    if has_diff:
        return
    if recipe.keep_categories is not None:
        raise _refuse(recipe, KEEP_CATEGORIES_NO_DIFF.format(template=template.name))
    for reviewer, options in recipe.reviewer_options.items():
        if not options.tools:
            raise _refuse(
                recipe, NO_TOOLS_REVIEWER_NO_DIFF.format(reviewer=reviewer, template=template.name)
            )


def _refuse_verifiers(recipe: Recipe, template: ReviewTemplate, has_diff: bool) -> None:
    """A verifier must be able to check a claim and to be called at all (953 D5)."""
    verifiers = recipe.verifiers or ()
    if verifiers and not has_diff:
        raise _refuse(
            recipe,
            f"verifier '{verifiers[0]}' needs a diff; "
            f"template '{template.name}' has no diff input here",
        )
    for alias in verifiers:
        if (reason := unusable_alias_reason("verifier", alias)) is not None:
            raise _refuse(recipe, reason)
        if (reason := missing_key_reason("verifier", alias)) is not None:
            raise MissingKeyError(str(_refuse(recipe, reason)))


def unusable_alias_reason(role: str, alias: str) -> str | None:
    """Why *alias* could not check a claim against code as *role* even with a key, or ``None``.

    It must be allowed tools, and have a known provider profile. ``missing_key_reason()`` is
    asked next.
    """
    if not model_allows_tools(alias):
        return f"{role} '{alias}' has tool_use = false and could not read the code to check a claim"
    _, profile_name = resolve_model_alias(alias)
    if profile_name is None:
        return f"{role} '{alias}' has no provider profile"
    try:
        get_profile(profile_name)
    except KeyError as exc:
        return f"{role} '{alias}': {exc.args[0]}"
    return None


def missing_key_reason(role: str, alias: str) -> str | None:
    """Which key variable of *alias*'s profile is unset, or ``None``.

    For an alias without an ``unusable_alias_reason()``, so its profile exists. Only the
    profile's own variable is read: the auth strategy would also accept ``OPENAI_API_KEY``
    for any profile. A profile with no key variable has nothing to check.
    """
    _, profile_name = resolve_model_alias(alias)
    assert profile_name is not None  # unusable_alias_reason
    profile = get_profile(profile_name)
    if profile.api_key_env is not None and not os.environ.get(profile.api_key_env):
        return f"{role} '{alias}' needs {profile.api_key_env}, which is unset or empty"
    return None


def validate_recipe_review(
    ref: RecipeRef,
    *,
    template: ReviewTemplate,
    has_diff: bool,
    explicit_profile: str | None,
    no_tools: bool,
    caller_rules: bool = False,
    effort: Effort | None = None,
) -> None:
    """Raise ``ReviewModelError`` naming the recipe and member when the recipe cannot run
    as this review: unknown member alias, ``pool: true``, judge template, combs, verifiers,
    a category filter or a no-tools reviewer with no diff, a verifier with no tools or no
    key, a command reviewer that cannot run here, an asked *effort* a reviewer does not take,
    an explicit profile, or a tool-less review.

    *caller_rules* says the caller gave rules of its own, which a command would not get;
    rules squadron finds by itself are not that (957 D2)."""
    recipe = ref.recipe
    check_recipe_members(recipe, effort)
    if recipe.pool:
        raise _refuse(
            recipe,
            "pool: true is refused in a review; a random reviewer pick could change "
            "the verdict between revise rounds",
        )
    if template.is_judge:
        raise _refuse(recipe, f"template '{template.name}' is a judge template; recipes are refused")
    if recipe.combs and not has_diff:
        raise _refuse(
            recipe,
            f"comb '{recipe.combs[0]}' needs a diff; template '{template.name}' has no diff input here",
        )
    _refuse_verifiers(recipe, template, has_diff)
    _refuse_commands(recipe, template, has_diff, caller_rules)
    _refuse_without_diff_inputs(recipe, template, has_diff)
    if explicit_profile is not None:
        raise _refuse(
            recipe,
            f"profile '{explicit_profile}' is refused; each stage's alias decides its profile",
        )
    if no_tools:
        # Combs always get read tools and a reviewer's provider may bring its own, so a
        # tool-less recipe review cannot be honored for every stage.
        raise _refuse(recipe, "a tool-less review (allowed_tools: [] or --no-tools) is refused")


def resolve_review_model_ref(
    name: str,
    *,
    profile_source: bool,
    search_dirs: Sequence[Path],
    template: ReviewTemplate | None,
    has_diff: bool,
    explicit_profile: str | None,
    no_tools: bool,
    caller_rules: bool = False,
    effort: Effort | None = None,
) -> ReviewModelRef:
    """The one entry point every site uses: classify *name*, then refuse a recipe that
    cannot run as this review. With no *template* (it is not known yet, or a placeholder),
    only the recipe's member aliases are checked. An asked *effort* is checked against a
    recipe's reviewers and returned on the ref; for one model the caller checks it."""
    ref = classify_review_model(name, profile_source=profile_source, search_dirs=search_dirs)
    if isinstance(ref, RecipeRef):
        if template is None:
            check_recipe_members(ref.recipe, effort)
        else:
            validate_recipe_review(
                ref,
                template=template,
                has_diff=has_diff,
                explicit_profile=explicit_profile,
                no_tools=no_tools,
                caller_rules=caller_rules,
                effort=effort,
            )
        return replace(ref, reviewer_effort=effort)
    return ref
