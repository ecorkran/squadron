"""Recipes (slice 430, D2; moved here in slice 434): reviewers as fan-out or a pool,
then ordered combs.

A recipe file is YAML: ``name``, ``reviewers`` (one entry = a single reviewer), optional
``pool`` (default false) and ``combs`` (default none). Combs run on each reviewer's output
separately, so a recipe needs one review stage per reviewer plus, per reviewer, one comb
stage for each prefix of its comb chain.

Slice 437 adds two optional keys: ``reviewer_options`` (alias to ``tools`` / ``rules``,
D1-D3) and ``keep_categories`` (the category filter, D5).

Slice 435 adds ``repeat`` (a reviewer option, 1 or 2, D1) and ``dedupe`` (the alias that
groups the duplicate findings of two reviewer runs, D3: one reviewer run twice, or two
reviewers). A repeated reviewer needs one review stage per repeat; a recipe with ``dedupe``
needs one dedupe stage.

Slice 953 adds ``verifiers``: aliases that confirm or dispute, after the dedupe stage, the
findings only one reviewer run raised. Each reviewer run needs one verify stage per prefix
of the list, listed after the dedupe stage.

Slice 957 adds the reviewer option ``command``: the reviewer's alias runs that Claude Code
command on the diff instead of squadron's own review (957 D1).
"""

from __future__ import annotations

import hashlib
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast

import yaml
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StrictInt,
    ValidationError,
    field_validator,
    model_validator,
)

from squadron.core.finding_categories import ReviewCategory
from squadron.core.yaml_file import load_yaml_file
from squadron.metrology.recall_run_models import StageKind
from squadron.review.command_review.request import CODE_REVIEW_COMMAND

RECIPE_SUFFIX = ".yaml"
#: Issue that tracks a recipe with both a category filter and combs.
KEEP_CATEGORIES_COMBS_ISSUE = "#392"
_LOADER_SET_OPTIONS = ("rules_path", "rules_content")
#: The most runs of one reviewer a recipe may ask for: what was measured (435 D1).
MAX_REPEAT = 2
#: The reviewer runs a dedupe compares: the measured prompt has a first and a second.
DEDUPE_RUNS = 2


class RecipeError(Exception):
    """A recipe file is unreadable or invalid."""

    def __init__(self, path: Path, reason: str) -> None:
        super().__init__(f"{path}: {reason}")
        self.path = path
        self.reason = reason


class ReviewerOptions(BaseModel):
    """What one reviewer of a recipe is called with beyond its alias (437 D1-D3).

    ``tools`` and ``rules`` (a file name beside the recipe) are written in the recipe
    file; ``rules_path`` and ``rules_content`` are set by ``load_recipe`` after it reads
    the rules file and are refused in the file itself.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    tools: bool = True
    rules: str | None = None
    #: How many times the reviewer runs (435 D1).
    repeat: StrictInt = Field(default=1, ge=1, le=MAX_REPEAT)
    #: The Claude Code command that does the review (957 D1); ``None`` is squadron's own.
    command: str | None = None
    rules_path: Path | None = None
    rules_content: str | None = None

    @model_validator(mode="before")
    @classmethod
    def _refuse_loader_set(cls, data: object) -> object:
        original = data
        written = cast(dict[str, Any], data) if isinstance(data, dict) else {}
        for key in _LOADER_SET_OPTIONS:
            if key in written:
                raise ValueError(f"{key} is set by the loader and cannot be written in a recipe")
        return original

    @model_validator(mode="after")
    def _check_command(self) -> ReviewerOptions:
        if self.command is None:
            return self
        if self.command != CODE_REVIEW_COMMAND:
            raise ValueError(f"unknown command {self.command!r}; valid: {CODE_REVIEW_COMMAND}")
        if not self.tools:
            raise ValueError(f"command: {self.command} reads the diff with tools; remove tools: false")
        if self.rules is not None:
            raise ValueError(f"command: {self.command} gets no rules file; remove rules")
        return self


def rules_sha256(options: ReviewerOptions) -> str | None:
    """sha256 of the reviewer's rules content, ``None`` with no rules: the one place it is hashed."""
    if options.rules_content is None:
        return None
    return hashlib.sha256(options.rules_content.encode("utf-8")).hexdigest()


class Recipe(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    name: str
    reviewers: tuple[str, ...]
    pool: bool = False
    combs: tuple[str, ...] = ()
    reviewer_options: Mapping[str, ReviewerOptions] = Field(default_factory=dict)
    keep_categories: tuple[ReviewCategory, ...] | None = None
    #: The alias that groups the duplicate findings of two reviewer runs (435 D3).
    dedupe: str | None = None
    #: The aliases asked in order to confirm or dispute findings (953 D1, D3).
    verifiers: tuple[str, ...] | None = None

    def __hash__(self) -> int:
        # Explicit: the generated hash fails on the ``reviewer_options`` mapping.
        return hash(
            (
                self.name,
                self.reviewers,
                self.pool,
                self.combs,
                tuple(self.reviewer_options.items()),
                self.keep_categories,
                self.dedupe,
                self.verifiers,
            )
        )

    def repeats(self, reviewer: str) -> int:
        """How many times *reviewer* runs: its ``repeat`` option, 1 when it has none."""
        options = self.reviewer_options.get(reviewer)
        return options.repeat if options is not None else 1

    def command(self, reviewer: str) -> str | None:
        """The Claude Code command *reviewer* runs; ``None`` for squadron's own review."""
        options = self.reviewer_options.get(reviewer)
        return options.command if options is not None else None

    @property
    def has_command(self) -> bool:
        """Whether any reviewer runs a Claude Code command."""
        return any(self.command(reviewer) is not None for reviewer in self.reviewers)

    @property
    def sends_rules(self) -> bool:
        """Whether any reviewer gets the project's rules: a command does not (957 D6)."""
        return any(self.command(reviewer) is None for reviewer in self.reviewers)

    @property
    def member_aliases(self) -> tuple[str, ...]:
        """Every alias the recipe calls: reviewers, combs, the dedupe alias, then verifiers."""
        dedupe = (self.dedupe,) if self.dedupe is not None else ()
        return (*self.reviewers, *self.combs, *dedupe, *(self.verifiers or ()))

    def call_options(self, reviewer: str) -> ReviewerOptions | None:
        """The options that change how *reviewer* is called; ``None`` when it has none.

        All-default options change nothing and give the same stage identity as no options,
        so they are ``None`` too. ``repeat`` says how often the reviewer runs, not how it is
        called, so options that set only ``repeat`` are ``None`` as well (435 D2).
        """
        options = self.reviewer_options.get(reviewer)
        if options is None or options.model_copy(update={"repeat": 1}) == ReviewerOptions():
            return None
        return options

    @field_validator("keep_categories", mode="before")
    @classmethod
    def _known_categories(cls, value: object) -> object:
        # Checked before the enum's own error, which does not carry the offending input.
        original = value
        given = cast(Sequence[Any], value) if isinstance(value, (list, tuple)) else ()
        valid = [category.value for category in ReviewCategory]
        for item in given:
            if item not in valid:
                raise ValueError(f"unknown category {item!r}; valid: {', '.join(valid)}")
        return original

    @model_validator(mode="after")
    def _checks(self) -> Recipe:
        unknown = sorted(set(self.reviewer_options) - set(self.reviewers))
        if unknown:
            raise ValueError(f"reviewer_options names aliases not in reviewers: {unknown}")
        if self.keep_categories is not None and not self.keep_categories:
            raise ValueError("keep_categories is empty; omit it for no filter")
        if self.keep_categories is not None and self.combs:
            raise ValueError(
                f"keep_categories with combs is not supported ({KEEP_CATEGORIES_COMBS_ISSUE})"
            )
        if not self.reviewers:
            raise ValueError("a recipe needs at least one reviewer")
        if len(set(self.reviewers)) != len(self.reviewers):
            raise ValueError(f"duplicate reviewers: {list(self.reviewers)}")
        if self.pool and len(self.reviewers) < 2:
            raise ValueError("pool: true needs at least two reviewers")
        self._check_repeat_and_dedupe()
        self._check_verifiers()
        return self

    def _check_verifiers(self) -> None:
        if self.verifiers is None:
            return
        if not self.verifiers:
            raise ValueError("verifiers is empty; omit it for no verifier")
        if len(set(self.verifiers)) != len(self.verifiers):
            raise ValueError(f"duplicate verifiers: {list(self.verifiers)}")
        if self.combs:
            raise ValueError("verifiers with combs is not supported")

    def _check_repeat_and_dedupe(self) -> None:
        repeated = [alias for alias in self.reviewers if self.repeats(alias) > 1]
        if repeated and self.combs:
            raise ValueError(f"repeat: {MAX_REPEAT} with combs is not supported ({repeated})")
        if self.dedupe is None:
            return
        if not self.dedupe:
            raise ValueError("dedupe is empty; omit it for no dedupe")
        if self.combs or self.pool:
            raise ValueError("dedupe with combs or pool: true is not supported")
        if sum(self.repeats(alias) for alias in self.reviewers) != DEDUPE_RUNS:
            raise ValueError(
                f"dedupe needs exactly two reviewer runs: one reviewer with repeat: {MAX_REPEAT}, "
                f"or two reviewers (reviewers: {list(self.reviewers)})"
            )


@dataclass(frozen=True)
class RequiredStage:
    """One stage a recipe needs per case run; ``chain`` is empty for a review and a dedupe,
    and for a comb or verify stage it names every alias asked up to and including this one.

    ``repeat`` tells the runs of a repeated reviewer apart (435 D2). A dedupe stage's
    ``reviewer`` is the dedupe alias.
    """

    kind: StageKind
    reviewer: str
    chain: tuple[str, ...]
    repeat: int = 1


def _error_reason(error: Any) -> str:
    """A validation error's message, led by its field path when it has one."""
    location = ".".join(str(part) for part in error["loc"])
    return f"{location}: {error['msg']}" if location else str(error["msg"])


def load_recipe(path: Path) -> Recipe:
    """Read and validate one recipe file; any problem raises ``RecipeError``."""
    try:
        raw: Any = load_yaml_file(path)
    except (OSError, UnicodeDecodeError, yaml.YAMLError) as exc:
        raise RecipeError(path, f"unreadable: {exc}") from exc
    if not isinstance(raw, dict):
        raise RecipeError(path, "not a YAML mapping")
    try:
        recipe = Recipe.model_validate(raw)
    except ValidationError as exc:
        reasons = "; ".join(_error_reason(error) for error in exc.errors())
        raise RecipeError(path, reasons) from exc
    if recipe.name != path.stem:
        raise RecipeError(path, f"name {recipe.name!r} does not match the file name {path.stem!r}")
    return _with_rules_read(path, recipe)


def _read_rules(recipe_path: Path, options: ReviewerOptions) -> ReviewerOptions:
    """*options* with its rules file read from the recipe's own directory (D3)."""
    if options.rules is None:
        return options
    name = options.rules
    if not name or Path(name).name != name or name in (".", ".."):
        raise RecipeError(
            recipe_path, f"rules {name!r} must be a file name beside the recipe, with no directory"
        )
    rules_path = (recipe_path.parent / name).resolve()
    try:
        content = rules_path.read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        raise RecipeError(recipe_path, f"rules file {name!r} not found at {rules_path}") from exc
    except UnicodeDecodeError as exc:
        raise RecipeError(recipe_path, f"rules file {name!r} is not UTF-8: {exc}") from exc
    except OSError as exc:
        raise RecipeError(recipe_path, f"rules file {name!r} unreadable: {exc}") from exc
    if not content.strip():
        raise RecipeError(recipe_path, f"rules file {name!r} is empty")
    return options.model_copy(update={"rules_path": rules_path, "rules_content": content})


def _with_rules_read(path: Path, recipe: Recipe) -> Recipe:
    if all(options.rules is None for options in recipe.reviewer_options.values()):
        return recipe
    read = {alias: _read_rules(path, options) for alias, options in recipe.reviewer_options.items()}
    return recipe.model_copy(update={"reviewer_options": read})


def required_stages(recipe: Recipe) -> tuple[RequiredStage, ...]:
    """Per reviewer and per repeat: its review stage, then one comb stage per chain prefix,
    in order; then the dedupe stage when the recipe has one; then, per reviewer and repeat,
    one verify stage per prefix of ``verifiers``."""
    stages: list[RequiredStage] = []
    for reviewer in recipe.reviewers:
        for repeat in range(1, recipe.repeats(reviewer) + 1):
            stages.append(RequiredStage(StageKind.REVIEW, reviewer, (), repeat))
            for depth in range(1, len(recipe.combs) + 1):
                stages.append(RequiredStage(StageKind.COMB, reviewer, recipe.combs[:depth], repeat))
    if recipe.dedupe is not None:
        stages.append(RequiredStage(StageKind.DEDUPE, recipe.dedupe, ()))
    verifiers = recipe.verifiers or ()
    for reviewer in recipe.reviewers:
        for repeat in range(1, recipe.repeats(reviewer) + 1):
            for depth in range(1, len(verifiers) + 1):
                stages.append(RequiredStage(StageKind.VERIFY, reviewer, verifiers[:depth], repeat))
    return tuple(stages)
