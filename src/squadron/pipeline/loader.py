"""Pipeline loader — load, discover, and validate pipeline definitions.

Loads pipeline YAML files from built-in, user, and project directories,
validates them via the Pydantic schema, and converts to PipelineDefinition.
"""

from __future__ import annotations

import dataclasses
import logging
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Any, cast

import yaml
from pydantic import ValidationError as PydanticValidationError

from squadron.core.models import Effort
from squadron.core.yaml_file import load_yaml_file
from squadron.data import data_dir
from squadron.pipeline.actions.gate import policy_contract
from squadron.pipeline.branch_rules import implement_branch_errors
from squadron.pipeline.control_params import REMOVED_STEP_MODEL
from squadron.pipeline.dispatch_keys import REPLY_FROM_KEY
from squadron.pipeline.loop_config import NOT_CONVERGING_KEY, PARENT_CONFLICT_KEY
from squadron.pipeline.models import PipelineDefinition, StepConfig, ValidationError
from squadron.pipeline.schema import PipelineSchema
from squadron.pipeline.step_effort import EFFORT_KEY
from squadron.pipeline.steps import StepTypeName
from squadron.recipes.model_ref import (
    AliasRef,
    RecipeRef,
    ReviewModelError,
    resolve_review_model_ref,
)
from squadron.recipes.recipe_search import production_recipe_dirs

_logger = logging.getLogger(__name__)

_BUILTIN_DIR = data_dir() / "pipelines"
_PROJECT_PIPELINES_REL = Path("project-documents/user/pipelines")


def _user_dir() -> Path:
    return Path.home() / ".config" / "squadron" / "pipelines"


def project_pipelines_dir(directory: Path) -> Path:
    """Where the project in *directory* keeps its own pipelines."""
    return directory / _PROJECT_PIPELINES_REL


def _project_dir() -> Path:
    return project_pipelines_dir(Path.cwd())


class PipelineInvalidError(ValueError):
    """A pipeline that loads but does not pass ``validate_pipeline()``."""

    def __init__(self, pipeline_name: str, errors: Sequence[ValidationError]) -> None:
        problems = "; ".join(f"{error.field}: {error.message}" for error in errors)
        super().__init__(f"Pipeline '{pipeline_name}' has validation errors: {problems}")


class PipelineSource(StrEnum):
    """Where a discovered pipeline was loaded from (slice 199 D1)."""

    BUILT_IN = "built-in"
    PROJECT = "project"
    USER = "user"


class PipelineScope(StrEnum):
    """Where a copied pipeline is written: the places a user can own pipelines (slice 940 D1)."""

    USER = "user"
    PROJECT = "project"


_SCOPE_SOURCE = {
    PipelineScope.USER: PipelineSource.USER,
    PipelineScope.PROJECT: PipelineSource.PROJECT,
}


def pipeline_target_dir(
    scope: PipelineScope,
    *,
    project_dir: Path | None = None,
    user_dir: Path | None = None,
) -> Path:
    """The directory ``_search_dirs`` searches for *scope*, where a copy must land to be found."""
    wanted = _SCOPE_SOURCE[scope]
    for directory, source in _search_dirs(project_dir=project_dir, user_dir=user_dir):
        if source is wanted:
            return directory
    raise ValueError(f"no pipeline directory for scope {scope!r}")


# Display order for listings. Separate from the scan order in discover_pipelines
# (built-in → user → project), which decides shadowing.
LISTING_ORDER: tuple[PipelineSource, ...] = (
    PipelineSource.BUILT_IN,
    PipelineSource.PROJECT,
    PipelineSource.USER,
)


@dataclass
class PipelineInfo:
    """Metadata about a discovered pipeline."""

    name: str
    description: str
    source: PipelineSource
    path: Path
    # Declared params in declaration order: name -> default, or REQUIRED_PARAM (174).
    params: dict[str, str] = dataclasses.field(default_factory=dict[str, str])
    # Every same-named pipeline this one hides, nearest first (slice 940 D1, #283).
    hidden: tuple[PipelineInfo, ...] = ()

    @property
    def shadows(self) -> PipelineSource | None:
        """The source of the pipeline this one directly hides, if any."""
        return self.hidden[0].source if self.hidden else None


@dataclass(frozen=True)
class PipelineLocation:
    """Where a pipeline name resolves, found without reading the file (slice 174)."""

    name: str
    source: PipelineSource
    path: Path


def pipeline_identity(path: Path) -> str:
    """A pipeline's name: its file stem, lowercased as lookup and run state do (#147)."""
    return path.stem.lower()


def _find_by_identity(directory: Path, identity: str) -> Path | None:
    """The pipeline file in *directory* whose identity is *identity*, if any.

    Matched on ``pipeline_identity`` rather than by building ``{identity}.yaml``, so
    ``P4.yaml`` is found as ``p4`` on a case-sensitive filesystem too.
    """
    if not directory.is_dir():
        return None
    for path in sorted(directory.glob("*.yaml")):
        if path.is_file() and pipeline_identity(path) == identity:
            return path
    return None


def load_pipeline_file(path: Path) -> PipelineDefinition:
    """Read a YAML file, validate via PipelineSchema, return PipelineDefinition.

    Raises FileNotFoundError if the file doesn't exist.
    Raises pydantic.ValidationError on structural validation failure.
    """
    raw = load_yaml_file(path)

    schema = PipelineSchema.model_validate(raw)
    return schema.to_definition(pipeline_identity(path))


def pipeline_file_path(name_or_path: str) -> Path | None:
    """The file *name_or_path* names when it is an existing file, else ``None``.

    The single decision ``load_pipeline`` and run recording use to tell a file
    path from a pipeline name.
    """
    candidate = Path(name_or_path)
    return candidate if candidate.is_file() else None


def load_pipeline(
    name_or_path: str,
    *,
    project_dir: Path | None = None,
    user_dir: Path | None = None,
) -> PipelineDefinition:
    """Load a pipeline by name or file path.

    If *name_or_path* is an existing file path, load directly.
    Otherwise treat as a pipeline name and search project → user → built-in
    directories for ``{name}.yaml``.

    Raises FileNotFoundError if the pipeline cannot be found.
    """
    source_file = pipeline_file_path(name_or_path)
    if source_file is not None:
        return load_pipeline_file(source_file)
    return load_named_pipeline(name_or_path, project_dir=project_dir, user_dir=user_dir)


def load_named_pipeline(
    name: str,
    *,
    project_dir: Path | None = None,
    user_dir: Path | None = None,
) -> PipelineDefinition:
    """Load the pipeline *name* from the project, user or built-in directory.

    Unlike ``load_pipeline``, a file of that name in the current directory is not looked
    for. With *project_dir* given, the current directory is not read at all.

    Raises FileNotFoundError if the pipeline cannot be found.
    """
    location = resolve_pipeline(name, project_dir=project_dir, user_dir=user_dir)
    definition = load_pipeline_file(location.path)
    _warn_on_missing_builtin_steps(location, definition)
    return definition


def _warn_on_missing_builtin_steps(location: PipelineLocation, definition: PipelineDefinition) -> None:
    """Warn when an override of a built-in pipeline lacks a step type the built-in has (#276).

    An override written before a step existed silently skips it, so say which step
    types are missing and whose file it is.
    """
    if location.source is PipelineSource.BUILT_IN:
        return
    builtin_path = _find_by_identity(_BUILTIN_DIR, location.name)
    if builtin_path is None:
        return
    missing = {s.step_type for s in load_pipeline_file(builtin_path).steps} - {
        s.step_type for s in definition.steps
    }
    if missing:
        _logger.warning(
            "pipeline %s (%s) overrides the built-in and lacks its %s step(s); "
            "compare it with the built-in and add them",
            location.name,
            location.path,
            ", ".join(sorted(missing)),
        )


def resolve_pipeline(
    name: str,
    *,
    project_dir: Path | None = None,
    user_dir: Path | None = None,
) -> PipelineLocation:
    """Find the file a pipeline *name* runs, by the search ``load_pipeline`` uses.

    Searches project → user → built-in, case-insensitively, without reading the
    file, so a pipeline that fails validation can still be located. A path is
    not a name and is not found.

    Raises FileNotFoundError naming the searched directories.
    """
    identity = name.lower()
    search_dirs = _search_dirs(project_dir=project_dir, user_dir=user_dir)
    for directory, source in search_dirs:
        yaml_path = _find_by_identity(directory, identity)
        if yaml_path is not None:
            return PipelineLocation(identity, source, yaml_path)
    raise FileNotFoundError(
        f"Pipeline '{identity}' not found in any pipeline directory. "
        f"Searched: {[str(directory) for directory, _ in search_dirs]}"
    )


def _search_dirs(
    *,
    project_dir: Path | None = None,
    user_dir: Path | None = None,
) -> list[tuple[Path, PipelineSource]]:
    """Return pipeline directories in search order (highest priority first)."""
    proj = project_dir if project_dir is not None else _project_dir()
    user = user_dir if user_dir is not None else _user_dir()
    return [
        (proj, PipelineSource.PROJECT),
        (user, PipelineSource.USER),
        (_BUILTIN_DIR, PipelineSource.BUILT_IN),
    ]


def discover_pipelines(
    *,
    project_dir: Path | None = None,
    user_dir: Path | None = None,
) -> list[PipelineInfo]:
    """Discover all available pipelines from all sources.

    Scans built-in → user → project directories for ``*.yaml`` files.
    Later sources overwrite earlier ones by pipeline name (project wins). A name whose
    winning file is invalid is left out, because ``load_pipeline`` picks that file too and
    fails (#428). Returns a sorted list of PipelineInfo.
    """
    source_dirs: list[tuple[Path, PipelineSource]] = [
        (_BUILTIN_DIR, PipelineSource.BUILT_IN),
    ]

    user = user_dir if user_dir is not None else _user_dir()
    source_dirs.append((user, PipelineSource.USER))

    proj = project_dir if project_dir is not None else _project_dir()
    source_dirs.append((proj, PipelineSource.PROJECT))

    found: dict[str, PipelineInfo] = {}
    broken: set[str] = set()

    for directory, source in source_dirs:
        if not directory.is_dir():
            continue
        for yaml_path in sorted(directory.glob("*.yaml")):
            pipeline_name = pipeline_identity(yaml_path)
            try:
                raw = load_yaml_file(yaml_path)
                schema = PipelineSchema.model_validate(raw)
                previous = found.get(pipeline_name)
                found[pipeline_name] = PipelineInfo(
                    name=pipeline_name,
                    description=schema.description,
                    source=source,
                    path=yaml_path,
                    params=dict(schema.params),
                    hidden=(previous, *previous.hidden) if previous is not None else (),
                )
                broken.discard(pipeline_name)
            except (OSError, UnicodeDecodeError, yaml.YAMLError, PydanticValidationError):
                # Narrowed to: unreadable file, not UTF-8, malformed YAML, or a document
                # shape that fails PipelineSchema validation. One bad
                # pipeline file must not stop the rest of the directory scan.
                _logger.warning("Skipping invalid pipeline file: %s", yaml_path, exc_info=True)
                # A directory or a dangling link hides nothing: lookup by name skips it.
                if yaml_path.is_file():
                    broken.add(pipeline_name)

    return sorted((p for p in found.values() if p.name not in broken), key=lambda p: p.name)


# Step types that once existed; a pipeline still using one gets told what to do.
_REMOVED_STEP_TYPES: dict[str, str] = {
    "squash": "The 'squash' step was removed in 0.24.12; delete it from this pipeline file.",
}

# Step keys that are refused in every run, not only with ``--strict``, and what to use instead.
_REMOVED_STEP_KEYS: dict[str, str] = {
    REMOVED_STEP_MODEL: (
        "'step_model' never had any effect and is no longer accepted; use 'model:', "
        "and 'review.model:' for the step's review"
    ),
}


def removed_key_errors(steps: Sequence[StepConfig]) -> list[ValidationError]:
    """One error per removed key a step has, at any depth (#481)."""
    from squadron.pipeline.steps import get_step_type, list_step_types

    registered = list_step_types()
    errors: list[ValidationError] = []
    for step in steps:
        errors.extend(
            ValidationError(
                field=f"steps[{step.name}].{key}", message=message, action_type=step.step_type
            )
            for key, message in _REMOVED_STEP_KEYS.items()
            if key in step.config
        )
        if step.step_type in registered:
            errors.extend(removed_key_errors(body_steps(get_step_type(step.step_type), step)))
    return errors


def unknown_key_errors(steps: Sequence[StepConfig]) -> list[ValidationError]:
    """One error per config key a step's type does not read (slice 949 D7, D8).

    Keys the executor reads on any step (``EXECUTOR_STEP_KEYS``) are accepted. Container
    bodies are walked through ``inner_steps``; a step of an unregistered type is already
    an error elsewhere and is not inspected.
    """
    from squadron.pipeline.steps import bootstrap_step_types, get_step_type, list_step_types
    from squadron.pipeline.steps.protocol import EXECUTOR_STEP_KEYS

    bootstrap_step_types()
    registered = list_step_types()
    accepted = EXECUTOR_STEP_KEYS | _REMOVED_STEP_KEYS.keys()  # removed ones have their own error
    errors: list[ValidationError] = []
    for step in steps:
        if step.step_type not in registered:
            continue
        step_impl = get_step_type(step.step_type)
        for key in sorted(set(step.config) - step_impl.known_keys - accepted):
            errors.append(
                ValidationError(
                    field=f"steps[{step.name}].{key}",
                    message=(
                        f"unknown key '{key}'; {step.step_type} accepts {sorted(step_impl.known_keys)}"
                    ),
                    action_type=step.step_type,
                )
            )
        errors.extend(unknown_key_errors(body_steps(step_impl, step)))
    return errors


def body_steps(step_impl: object, step: StepConfig) -> list[StepConfig]:
    """The steps a container step runs as its body; empty for a leaf step.

    Same shape of test classification.py uses for ``inner_steps``: only container types
    define ``body_steps``. It is separate from ``inner_steps`` because fan_out's
    ``inner_steps`` is a synthetic classification step, not the step its branches run.
    """
    body_steps_fn = getattr(step_impl, "body_steps", None)
    return body_steps_fn(step) if body_steps_fn is not None else []


def parent_conflict_key_errors(
    steps: Sequence[StepConfig], *, nested: bool = False
) -> list[ValidationError]:
    """A loop's pause keys anywhere but a top-level ``loop:`` step (438 D4, 952 D4).

    ``on_parent_conflict`` and ``on_not_converging``: a sub-field loop runs no check.
    A loop inside an ``each`` or ``fan_out`` body would lose its pause record, because
    the container builds its own result.
    """
    from squadron.pipeline.steps import bootstrap_step_types, get_step_type, list_step_types

    bootstrap_step_types()
    registered = list_step_types()
    errors: list[ValidationError] = []
    for step in steps:
        errors.extend(_misplaced_pause_keys(step, nested=nested))
        if step.step_type in registered:
            body = body_steps(get_step_type(step.step_type), step)
            errors.extend(parent_conflict_key_errors(body, nested=True))
    return errors


def _misplaced_pause_keys(step: StepConfig, *, nested: bool) -> list[ValidationError]:
    loop_raw = step.config.get("loop")
    is_loop = step.step_type == StepTypeName.LOOP
    errors: list[ValidationError] = []
    for key in (PARENT_CONFLICT_KEY, NOT_CONVERGING_KEY):
        needs_top_level = f"'{key}' needs a top-level 'loop:' step"
        if not is_loop and isinstance(loop_raw, dict) and key in loop_raw:
            errors.append(
                ValidationError(
                    field=f"steps[{step.name}].loop.{key}",
                    message=f"{needs_top_level}; step '{step.name}' uses the 'loop:' sub-field",
                    action_type=step.step_type,
                )
            )
        if is_loop and nested and key in step.config:
            errors.append(
                ValidationError(
                    field=f"steps[{step.name}].{key}",
                    message=f"{needs_top_level}; loop step '{step.name}' is inside another step",
                    action_type=step.step_type,
                )
            )
    return errors


def validate_pipeline(
    definition: PipelineDefinition,
    *,
    strict: bool = False,
    cwd: str,
) -> list[ValidationError]:
    """Semantic validation of a pipeline definition.

    Checks beyond structural schema validation:
    - Step types are registered in the step type registry
    - Model aliases resolve; a review model may be a recipe found under ``cwd``
    - Review template names exist
    - Param placeholders in step configs reference declared params
    - With ``strict``, no step carries a key its step type does not read
    """
    from squadron.models.aliases import resolve_model_alias
    from squadron.pipeline.control_params import reserved_param_error
    from squadron.pipeline.effort_validation import effort_key_errors
    from squadron.pipeline.steps import (
        bootstrap_step_types,
        get_step_type,
        list_step_types,
    )

    bootstrap_step_types()
    from squadron.review.templates import list_templates, load_all_templates

    # Ensure review templates are loaded for template name validation
    if not list_templates():
        load_all_templates()

    errors: list[ValidationError] = []
    registered = list_step_types()
    declared_params = set(definition.params.keys())
    for key in sorted(declared_params):
        if (reserved := reserved_param_error(key)) is not None:
            errors.append(
                ValidationError(field=f"params.{key}", message=reserved, action_type="pipeline")
            )
    prior_step_names: set[str] = set()
    prior_step_types: dict[str, str] = {}

    # Validate pipeline-level model alias
    if definition.model is not None:
        _validate_model_alias(definition.model, "model", errors, resolve_model_alias)

    for step in definition.steps:
        # Check step type is registered
        if step.step_type not in registered:
            removed = _REMOVED_STEP_TYPES.get(step.step_type)
            message = removed or f"Unknown step type '{step.step_type}'. Registered: {registered}"
            errors.append(
                ValidationError(field="step_type", message=message, action_type=step.step_type)
            )
        else:
            # Delegate to step type's own validate()
            step_impl = get_step_type(step.step_type)
            errors.extend(step_impl.validate(step))

        # Model aliases and review templates, for the step and every step in its body (#414)
        _validate_step_names(step, errors, cwd, definition.params)
        for nested in _nested_steps(step, registered):
            _validate_step_names(nested, errors, cwd, definition.params)

        # Validate param placeholders
        _validate_param_placeholders(step, declared_params, errors)

        # Validate gate judge_from/review_from name real prior steps (F005)
        _validate_gate_references(step, prior_step_names, errors)

        # Validate reply_from names an earlier top-level dispatch step (slice 949 D3)
        _validate_reply_references(step, prior_step_types, errors)

        prior_step_names.add(step.name)
        prior_step_types[step.name] = step.step_type

    errors.extend(removed_key_errors(definition.steps))
    errors.extend(implement_branch_errors(definition.steps))
    errors.extend(parent_conflict_key_errors(definition.steps))
    errors.extend(effort_key_errors(definition.steps, definition.params))
    if strict:
        from squadron.pipeline.isolation_validation import no_tools_isolation_errors

        errors.extend(unknown_key_errors(definition.steps))
        errors.extend(no_tools_isolation_errors(definition))
    return errors


def _nested_steps(step: StepConfig, registered: list[str]) -> Iterator[StepConfig]:
    """Every step inside *step*'s body, at any depth (an ``each`` or ``loop`` body)."""
    from squadron.pipeline.steps import get_step_type

    if step.step_type not in registered:
        return
    # Only container step types (each, loop, fan_out) define inner_steps.
    inner_steps = getattr(get_step_type(step.step_type), "inner_steps", None)
    body: list[StepConfig] = inner_steps(step) if inner_steps is not None else []
    for inner in body:
        yield inner
        yield from _nested_steps(inner, registered)


def _validate_step_names(
    step: StepConfig, errors: list[ValidationError], cwd: str, params: dict[str, object]
) -> None:
    """Check the model aliases and the review template one step names."""
    from squadron.pipeline.effort_validation import possible_levels

    model_val = step.config.get("model")
    if isinstance(model_val, str):
        if step.step_type == StepTypeName.REVIEW:
            levels = possible_levels(step.config.get(EFFORT_KEY), params)
            _validate_review_model(model_val, f"steps[{step.name}].model", errors, cwd, levels)
        else:
            _validate_model_alias(model_val, f"steps[{step.name}].model", errors, None)
    review_model = _review_dict_model(step)
    if review_model is not None:
        levels = possible_levels(_review_dict_value(step, EFFORT_KEY), params)
        _validate_review_model(review_model, f"steps[{step.name}].review.model", errors, cwd, levels)
    _validate_review_template(step, errors, None)


def _validate_model_alias(
    alias: str,
    field: str,
    errors: list[ValidationError],
    resolver: object,
) -> None:
    """Check that a model alias resolves. Skip placeholders."""
    if "{" in alias:
        return  # Contains param placeholder — skip at validation time
    from squadron.models.aliases import resolve_model_alias

    _model_id, profile = resolve_model_alias(alias)
    if profile is None:
        errors.append(
            ValidationError(
                field=field,
                message=f"Model alias '{alias}' did not resolve to a known alias",
                action_type="pipeline",
            )
        )


def _review_dict_model(step: StepConfig) -> str | None:
    """The ``model`` of a step's ``review: {template, model}`` block, if it names one."""
    model = _review_dict_value(step, "model")
    return model if isinstance(model, str) else None


def _review_dict_value(step: StepConfig, key: str) -> object:
    """What a step's ``review: {…}`` block holds under ``key``, if anything."""
    review_val = step.config.get("review")
    return cast(dict[str, object], review_val).get(key) if isinstance(review_val, dict) else None


def _validate_review_model(
    name: str,
    field: str,
    errors: list[ValidationError],
    cwd: str,
    levels: Sequence[Effort | None] = (None,),
) -> None:
    """A review model name may be an alias or a recipe (slice 434, D2). Skip placeholders.

    An alias keeps the alias check; a recipe has its member aliases checked. The template
    and profile refusals run at the pre-run classification, where the step is resolved.
    ``levels`` are the efforts the step may run at; the model is refused, with the reason
    for the first, only when it can run at none of them (slice 958 D5).
    """
    if "{" in name:
        return
    refusals: list[ReviewModelError] = []
    ref: AliasRef | RecipeRef | None = None
    for level in levels:
        try:
            ref = resolve_review_model_ref(
                name,
                profile_source=False,
                search_dirs=production_recipe_dirs(Path(cwd)),
                template=None,
                has_diff=False,
                explicit_profile=None,
                no_tools=False,
                effort=level,
            )
            break
        except ReviewModelError as exc:
            refusals.append(exc)
    if ref is None:
        message = str(refusals[0])
        errors.append(ValidationError(field=field, message=message, action_type="pipeline"))
        return
    if isinstance(ref, AliasRef):
        _validate_model_alias(name, field, errors, None)


def _validate_review_template(
    step: StepConfig,
    errors: list[ValidationError],
    get_template_fn: object,
) -> None:
    """Check review template references in step config."""
    from squadron.review.templates import get_template

    review_val = step.config.get("review")
    template_name: str | None = None

    if isinstance(review_val, str):
        template_name = review_val
    elif isinstance(review_val, dict):
        review_dict = cast(dict[str, Any], review_val)
        tpl: object = review_dict.get("template")
        if isinstance(tpl, str):
            template_name = tpl

    if template_name is None:
        return
    if "{" in template_name:
        return  # Contains param placeholder — skip

    if get_template(template_name) is None:
        errors.append(
            ValidationError(
                field=f"steps[{step.name}].review.template",
                message=f"Review template '{template_name}' not found",
                action_type=step.step_type,
            )
        )


def _validate_gate_references(
    step: StepConfig,
    prior_step_names: set[str],
    errors: list[ValidationError],
) -> None:
    """Check a gate step's reference fields each name a prior step (F005).

    Which fields those are depends on the gate's policy, so they come from the
    policy contract rather than a literal tuple — otherwise a findings-addressed
    gate's review_from would go silently unchecked.

    A step type's own validate() only sees its own config, so this cross-step
    check — the named step must exist and run before this gate — belongs here,
    where all steps are in scope. Fails fast at load time rather than deferring
    to GateAction's execute-time UNKNOWN fallback.

    Walks top-level steps only. Loop bodies are validated by LoopStepType,
    which is where the body is in scope.
    """
    if step.step_type != "gate":
        return

    contract = policy_contract(step.config.get("policy"))
    if contract is None:
        return  # invalid policy — GateStepType.validate reports it

    for field in contract.required:
        value = step.config.get(field)
        if not isinstance(value, str):
            continue  # missing/non-string is GateStepType.validate's concern
        if "{" in value:
            continue  # contains param placeholder — skip
        if value not in prior_step_names:
            errors.append(
                ValidationError(
                    field=f"steps[{step.name}].{field}",
                    message=(f"Gate '{field}' references '{value}', which is not a prior step"),
                    action_type=step.step_type,
                )
            )


def _validate_reply_references(
    step: StepConfig,
    prior_step_types: dict[str, str],
    errors: list[ValidationError],
) -> None:
    """Check ``reply_from`` names an earlier top-level dispatch step, and is not nested (D3).

    Like the gate check, this is cross-step, so it lives here where every step is in scope.
    A ``{param}`` value is skipped. Container bodies are walked only to reject a nested
    ``reply_from``: three different key schemes apply inside loop, each and fan_out
    bodies, so the hand-off is top-level only.
    """
    from squadron.pipeline.steps import StepTypeName

    reply_from = step.config.get(REPLY_FROM_KEY)
    if isinstance(reply_from, str) and "{" not in reply_from:
        referenced_type = prior_step_types.get(reply_from)
        if referenced_type is None:
            message = f"'{REPLY_FROM_KEY}' names '{reply_from}', which is not an earlier step"
        elif referenced_type != StepTypeName.DISPATCH:
            message = (
                f"'{REPLY_FROM_KEY}' names '{reply_from}', a {referenced_type} step; "
                "it must be a dispatch step"
            )
        else:
            message = ""
        if message:
            errors.append(
                ValidationError(
                    field=f"steps[{step.name}].{REPLY_FROM_KEY}",
                    message=message,
                    action_type=step.step_type,
                )
            )
    _reject_nested_reply_from(step, errors)


def _reject_nested_reply_from(step: StepConfig, errors: list[ValidationError]) -> None:
    """Report every ``reply_from`` inside *step*'s container body, at any depth."""
    from squadron.pipeline.steps import get_step_type, list_step_types

    if step.step_type not in list_step_types():
        return
    for inner in body_steps(get_step_type(step.step_type), step):
        if REPLY_FROM_KEY in inner.config:
            errors.append(
                ValidationError(
                    field=f"steps[{inner.name}].{REPLY_FROM_KEY}",
                    message=f"'{REPLY_FROM_KEY}' is supported on top-level steps only",
                    action_type=inner.step_type,
                )
            )
        _reject_nested_reply_from(inner, errors)


def _validate_param_placeholders(
    step: StepConfig,
    declared_params: set[str],
    errors: list[ValidationError],
) -> None:
    """Check that {param_name} placeholders in config reference declared params."""
    import re

    # Match {name} or {name.attr} style placeholders
    placeholder_re = re.compile(r"\{([\w.]+)\}")

    for key, value in step.config.items():
        if not isinstance(value, str):
            continue
        for match in placeholder_re.finditer(value):
            ref = match.group(1)
            # Dotted references like {slice.index} are loop variables
            # from the `each` step type — not pipeline params
            if "." in ref:
                continue
            if ref not in declared_params:
                errors.append(
                    ValidationError(
                        field=f"steps[{step.name}].{key}",
                        message=(f"Param placeholder '{{{ref}}}' references undeclared param '{ref}'"),
                        action_type=step.step_type,
                    )
                )
