"""Shared runtime resolution of a step's ``allowed_tools`` parameter.

Load-time validation (``pipeline.steps.utils.validate_allowed_tools``) is the single
authority on whether a name is registered; this is its runtime counterpart, narrowing the
already-validated value out of ``ActionContext.params`` for the actions that pass it to a
provider. Dispatch, review, and summary all use this one implementation so the three cannot
drift apart in how they read the same field.
"""

from __future__ import annotations

import logging
from enum import StrEnum
from typing import cast

from squadron.pipeline.actions import ActionType
from squadron.pipeline.failure_kind import FAILURE_KIND_KEY, FailureKind
from squadron.pipeline.models import ActionContext, ActionResult
from squadron.providers.base import ProviderCapabilities
from squadron.providers.loader import ensure_provider_loaded
from squadron.providers.profiles import get_profile
from squadron.providers.registry import get_provider
from squadron.tools.groups import expand_tool_names

_logger = logging.getLogger(__name__)


class DispatchRoute(StrEnum):
    """Which path a dispatch step takes to its model."""

    SESSION = "session"  # a persistent SDK session, whose tool set is fixed at connect time
    AGENT = "agent"  # a one-shot agent from the provider registry


def declares_no_tools(context: ActionContext) -> bool:
    """Whether the step set ``allowed_tools`` to an empty list (slice 949 D6).

    An absent key is not a declaration: it keeps each path's existing behavior.
    """
    return resolve_allowed_tools(context, ActionType.DISPATCH) == []


#: What a step writes to ask for no tools; the isolation message names it.
NO_TOOLS_DECLARATION = "allowed_tools: []"


def tool_isolation_error(
    *,
    step_name: str,
    model: str,
    provider: str,
    route: DispatchRoute,
    capabilities: ProviderCapabilities,
    declaration: str = NO_TOOLS_DECLARATION,
) -> str | None:
    """The error for a no-tools step whose route would still run tools, else ``None``.

    A persistent session fixes its tools when it connects, so it cannot drop them for one
    step. A provider that reads files itself brings tools of its own, and can run a step
    tool-less only when it honors an empty tool list (the SDK does; Codex does not yet).
    Reading the capability, never the provider's name, covers a new provider without a
    change here. The message names the property that is missing and the *declaration* that
    asked for no tools (a recipe reviewer's ``tools: false`` is one).
    """
    if route is DispatchRoute.SESSION:
        missing = "it resolved to a persistent session, whose tool set is fixed at connect time"
    elif capabilities.can_read_files and not capabilities.honors_empty_tools:
        missing = f"the '{provider}' provider brings tools of its own and cannot run with none"
    else:
        return None
    return (
        f"Step '{step_name}' declares '{declaration}' but cannot be isolated on model "
        f"'{model}': {missing}. Use a model whose provider can run without tools, or remove "
        f"'{declaration}'."
    )


def tool_isolation_failure(
    *,
    action_type: str,
    step_name: str,
    model: str,
    profile_name: str,
    route: DispatchRoute,
    declaration: str = NO_TOOLS_DECLARATION,
) -> ActionResult | None:
    """The failed result for a no-tools step on a route that runs tools, else ``None``.

    Shared by dispatch, review and summary so the refusal reads the same on all three
    (#306). The step fails before its model call, stamped ``TOOL_ISOLATION``.
    """
    provider_name = get_profile(profile_name).provider
    ensure_provider_loaded(provider_name)
    error = tool_isolation_error(
        step_name=step_name,
        model=model,
        provider=provider_name,
        route=route,
        capabilities=get_provider(provider_name).capabilities,
        declaration=declaration,
    )
    if error is None:
        return None
    _logger.warning("%s: step %s: %s", action_type, step_name, error)
    return ActionResult(
        success=False,
        action_type=action_type,
        outputs={},
        error=error,
        metadata={FAILURE_KIND_KEY: FailureKind.TOOL_ISOLATION.value},
    )


#: The step key that narrows a step's tools; ``[]`` asks for a tool-less step.
ALLOWED_TOOLS_KEY = "allowed_tools"
#: A review step's own rules text, from its config or the run's params.
RULES_CONTENT_KEY = "rules_content"


def resolve_allowed_tools(context: ActionContext, action_type: str) -> list[str] | None:
    """Narrow ``context.params["allowed_tools"]`` to a list of tool names.

    Group names are expanded to their members (slice 268 D1). Names are not re-checked
    against the tool registry here: load-time validation is the single authority (design
    D3). A malformed value is a defect that validation should have caught, so it raises
    rather than silently dropping tools — a silent drop reproduces exactly the
    no-op-with-prose failure this slice exists to prevent.
    """
    raw = context.params.get(ALLOWED_TOOLS_KEY)
    if raw is None:
        return None
    if not isinstance(raw, list) or not all(isinstance(name, str) for name in raw):  # pyright: ignore[reportUnknownVariableType]
        raise ValueError(f"{action_type}: 'allowed_tools' must be a list of tool names, got {raw!r}")
    return expand_tool_names(cast(list[str], raw))
