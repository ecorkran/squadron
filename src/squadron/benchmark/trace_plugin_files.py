"""Copying the fix-case trace plugin beside a sandbox (slice 422; removed with it in Task 24)."""

from __future__ import annotations

import shutil
from pathlib import Path

from squadron.benchmark.adapter import SandboxContext

PLUGIN_SUBDIR = "fixcase_plugin"


def trace_plugin_dir() -> Path:
    """The directory holding the trace plugin, located from this file, never the cwd."""
    return Path(__file__).parent / "pytest_trace"


def copy_trace_plugin(ctx: SandboxContext) -> Path:
    """Copy the plugin directory next to the sandbox (never into the tree) and return the copy."""
    plugin_dir = ctx.output_dir / PLUGIN_SUBDIR
    shutil.copytree(
        trace_plugin_dir(), plugin_dir, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__")
    )
    return plugin_dir
