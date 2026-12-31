"""[hidden] Execute a one-shot dispatch via a non-SDK provider profile.

Used by prompt-only pipeline rendering when a dispatch step is configured
with a non-SDK model alias. The harness invokes this command to perform
the actual dispatch call and print the result to stdout.
"""

from __future__ import annotations

import asyncio
import logging
import sys
from pathlib import Path

import typer

from squadron.core.models import Effort
from squadron.pipeline.actions.dispatch import one_shot_dispatch

_logger = logging.getLogger(__name__)


def dispatch_run(
    prompt_file: Path = typer.Option(..., "--prompt-file", help="Path to prompt text file."),
    model: str = typer.Option(..., "--model", help="Resolved model ID."),
    profile: str | None = typer.Option(None, "--profile", help="Provider profile name."),
    param: list[str] = typer.Option(
        [],
        "--param",
        "-p",
        help="key=value pipeline parameters (repeatable).",
    ),
    system_prompt: str | None = typer.Option(None, "--system-prompt", help="System prompt text."),
    effort: Effort | None = typer.Option(
        None,
        "--effort",
        help="Reasoning effort: the step's level or the alias's; omitted when neither sets one.",
    ),
) -> None:
    """[hidden] Run a one-shot dispatch via a non-SDK provider profile."""
    if not prompt_file.exists():
        print(f"Error: prompt file not found — {prompt_file}", file=sys.stderr)
        raise typer.Exit(code=1)

    try:
        prompt_text = prompt_file.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"Error: could not read prompt file — {exc}", file=sys.stderr)
        raise typer.Exit(code=1) from None

    params: dict[str, object] = {}
    for entry in param:
        if "=" not in entry:
            print(
                f"Error: --param value {entry!r} is missing '=' (expected key=value).",
                file=sys.stderr,
            )
            raise typer.Exit(code=1)
        key, _, value = entry.partition("=")
        params[key] = value

    resolved_profile = profile
    model_id = model

    if resolved_profile is None:
        from squadron.models.aliases import UnknownModelAliasError
        from squadron.pipeline.intelligence.pools.models import PoolNotFoundError
        from squadron.pipeline.resolver import (
            ModelPoolNotImplemented,
            ModelResolutionError,
            ModelResolver,
        )

        resolver = ModelResolver()
        try:
            model_id, resolved_profile_or_none = resolver.resolve(model)
            resolved_profile = resolved_profile_or_none or "sdk"
        except (
            UnknownModelAliasError,
            ModelResolutionError,
            ModelPoolNotImplemented,
            PoolNotFoundError,
        ) as exc:
            # Every error resolve() raises for a bad --model value, rendered
            # as a clean CLI exit rather than a traceback.
            _logger.exception("dispatch_run: model resolution failed")
            print(f"Error: model resolution failed — {exc}", file=sys.stderr)
            raise typer.Exit(code=1) from None

    try:
        result = asyncio.run(
            one_shot_dispatch(
                prompt=prompt_text,
                model_id=model_id,
                profile_name=resolved_profile,
                system_prompt=system_prompt or "",
                effort=effort,
            )
        )
    except KeyError as exc:
        print(f"Error: unknown profile — {exc}", file=sys.stderr)
        raise typer.Exit(code=1) from None
    except Exception as exc:  # noqa: BLE001
        # CLI process boundary: one_shot_dispatch calls out to an external
        # provider API, whose failure modes (network, auth, provider-side
        # errors) are not enumerable here. Rendered as a clean CLI exit.
        _logger.exception("dispatch_run: provider dispatch failed")
        print(f"Error: provider failure — {exc}", file=sys.stderr)
        raise typer.Exit(code=1) from None

    print(result)
