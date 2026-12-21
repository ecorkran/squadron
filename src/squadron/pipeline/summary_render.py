"""Shared helpers for rendering summary/compaction template instructions.

Loads a compaction template by name, gathers Context Forge project params
(best-effort), and renders placeholders.  Used by the ``_summary-instructions``
CLI command and potentially other summary-producing entry points.
"""

from __future__ import annotations

import os
from pathlib import Path

from squadron.config.keys import COMPACT_INSTRUCTIONS_KEY
from squadron.config.manager import get_config
from squadron.integrations.context_forge import (
    ContextForgeClient,
    ContextForgeError,
    ContextForgeNotAvailable,
)
from squadron.pipeline.compact_render import render_with_params
from squadron.pipeline.compaction_templates import load_compaction_template, render_instructions


def resolve_template_instructions(
    template_name: str,
    *,
    cwd: str = ".",
    params: dict[str, object] | None = None,
) -> str:
    """Load a compaction template, gather CF params, and render placeholders.

    Args:
        template_name: Name of the compaction template (e.g. ``"minimal"``).
        cwd: Working directory for CF param resolution.
        params: Render params used in place of the CF params, e.g. a pipeline step's own
            (slice 951 D5). ``None`` gathers them from Context Forge for ``cwd``.

    Returns:
        Rendered instruction text with placeholders substituted.

    Raises:
        FileNotFoundError: If no template with the given name exists.
    """
    template = load_compaction_template(template_name)
    render_params = gather_cf_params(cwd) if params is None else params
    # This entry point has no --keep/--summarize CLI flags, so keep/summarize
    # are always their defaults (empty/False) — routed through
    # render_instructions() so keep_section/summarize_section resolve to ""
    # instead of leaking as literal placeholder text (issue #21).
    return render_instructions(template, pipeline_params=render_params)


def configured_instructions(
    *,
    cwd: str = ".",
    params: dict[str, object] | None = None,
) -> str | None:
    """The literal ``compact.instructions`` rendered with params, or None when it is unset.

    Callers ask this before resolving ``compact.template``: the literal text wins when
    both are set (issue #403). *params* is as for ``resolve_template_instructions``.
    """
    literal = get_config(COMPACT_INSTRUCTIONS_KEY, cwd=cwd)
    if not isinstance(literal, str) or not literal.strip():
        return None
    render_params = gather_cf_params(cwd) if params is None else params
    return render_with_params(literal, render_params)


def resolve_template_suffix(
    template_name: str,
    *,
    cwd: str = ".",
) -> str:
    """Return the rendered suffix for a compaction template, or empty string.

    The suffix is appended verbatim to the clipboard content after the summary,
    bypassing LLM generation.  Returns ``""`` if the template has no suffix.

    Raises:
        FileNotFoundError: If no template with the given name exists.
    """
    template = load_compaction_template(template_name)
    params = gather_cf_params(cwd)
    return render_with_params(template.suffix, params) if template.suffix else ""


def gather_cf_params(cwd: str) -> dict[str, object]:
    """Return available render params from Context Forge (best-effort).

    Keys: ``project``, ``slice``, ``phase``.  Returns ``{}`` on any failure
    so that the lenient renderer leaves placeholders intact.
    """
    resolved_cwd = Path(cwd).resolve()
    project_name = resolved_cwd.name

    original_cwd = os.getcwd()
    try:
        try:
            os.chdir(resolved_cwd)
        except (FileNotFoundError, OSError):
            return {}
        try:
            info = ContextForgeClient().get_project()
        except (
            ContextForgeError,
            ContextForgeNotAvailable,
            FileNotFoundError,
            OSError,
        ):
            return {}
    finally:
        try:
            os.chdir(original_cwd)
        except OSError:
            pass

    # Only include non-empty values so that LenientDict leaves placeholders
    # intact for params CF doesn't know about.
    params: dict[str, object] = {"project": project_name}
    if info.slice:
        params["slice"] = info.slice
    if info.phase:
        params["phase"] = info.phase
    return params
