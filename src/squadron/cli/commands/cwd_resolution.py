"""Shared working-directory resolution for CLI commands.

``sq review code`` and ``sq pr show`` both anchor at the git root: an agent's
``cwd`` is its tool jail root, so a config ``cwd`` pointing at a subdirectory of
the repo makes every repo-relative path unreadable. This module holds that
resolution once so both commands resolve identically.

``metrology.py`` has its own, deliberately different ``_resolve_cwd`` that
ignores the ``cwd`` config key — that key scopes review document lookups inside
``project-documents/user``, which is the wrong root for metrology. It changes
for different reasons and is not folded in here.

The ``cli -> review`` import of ``find_git_root`` is an existing and permitted
direction. Modules under ``codehost/`` must not acquire it in either direction;
the import-graph test pins ``cli -> codehost -> core``.
"""

from __future__ import annotations

import logging
import os
import sys
from pathlib import Path

from squadron.cli.background.start_failure import printed_failure
from squadron.pipeline.start_failure_kind import StartFailureKind
from squadron.review.git_utils import find_git_root

_logger = logging.getLogger(__name__)


def resolve_cwd(cwd: str | None) -> str:
    """Resolve the working directory: CLI flag overrides config default.

    ``get_config`` is reached through :mod:`squadron.cli.commands.review` at
    call time rather than imported here. Nine test files fake the config by
    patching ``squadron.cli.commands.review.get_config``, and that seam covers
    every config key the review command reads; resolving through it keeps the
    cwd path on the established patch point instead of splitting the seam
    across two module paths. The import is function-local because ``review``
    imports this module.
    """
    if cwd is not None:
        return cwd
    from squadron.cli.commands import review

    config_val = review.get_config("cwd")
    if isinstance(config_val, str):
        return config_val
    return "."


def resolve_repo_cwd(cwd: str | None) -> str:
    """Resolve ``cwd`` and anchor it at the containing git root.

    Falls back to the resolved cwd when there is no git work tree (issue #86).
    """
    resolved_cwd = _existing_directory(resolve_cwd(cwd), from_flag=cwd is not None)
    return find_git_root(resolved_cwd) or resolved_cwd


def _existing_directory(directory: str, *, from_flag: bool) -> str:
    """*directory* with ``~`` expanded, or ``.`` for a configured folder missing below it.

    A folder below the process directory stands for the repository around it, which is the
    process directory's own. So a user-wide ``./project-documents/user`` works in a repository
    without that folder (issue #449), and outside a repository it counts as unset. Any other
    missing folder may name another repository, and is an error.
    """
    # os.path.expanduser leaves an unknown ``~user`` as it is, where Path.expanduser raises.
    expanded = os.path.expanduser(directory)
    path = Path(expanded)
    if path.is_dir():
        return expanded
    names_elsewhere = path.is_absolute() or ".." in path.parts or expanded.startswith("~")
    if not from_flag and not names_elsewhere:
        _logger.info("Configured cwd %s is not here; using the current directory", directory)
        return "."
    source = "--cwd" if from_flag else "config key 'cwd'; pass --cwd to use another"
    raise printed_failure(
        StartFailureKind.DIRECTORY_MISSING,
        f"there is no directory {directory} (from {source}).",
        file=sys.stderr,
    )
