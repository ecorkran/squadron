"""Which checkout a run belongs to (slice 481 D7)."""

from __future__ import annotations

import logging
from collections.abc import Callable
from pathlib import Path

from squadron.pipeline.state import RunState
from squadron.review.git_utils import checkout_root

_logger = logging.getLogger(__name__)

#: ``checkout_root()``, or a lookup that remembers its answers.
RootLookup = Callable[[Path], Path | None]


def project_root_to_record(directory: Path) -> str | None:
    """The root a run that starts in *directory* records; ``None`` with a warning without git."""
    root = checkout_root(directory)
    if root is None:
        _logger.warning("git cannot be run in %s, so the run records no project root", directory)
        return None
    return str(root)


def run_checkout_root(state: RunState, find_root: RootLookup = checkout_root) -> Path | None:
    """The checkout *state* belongs to; ``None`` when that cannot be told.

    An older record has no root, so it is looked up from its working directory. That
    needs the directory to exist still.
    """
    if state.project_root is not None:
        return Path(state.project_root)
    if state.working_directory is None or not Path(state.working_directory).is_dir():
        return None
    return find_root(Path(state.working_directory))
