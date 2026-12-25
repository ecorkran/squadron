"""Find files squadron ships that live outside ``src/`` in the repository.

The wheel build copies them into the package (``force-include`` in ``pyproject.toml``).
An editable install has no such copy, so the repository root is searched second. This is
the only module that knows about that fallback.
"""

from __future__ import annotations

import importlib.resources
from pathlib import Path


def _package_root() -> Path:
    """The installed ``squadron`` package; tests replace this to imitate a wheel or checkout."""
    return Path(str(importlib.resources.files("squadron")))


def bundled_path(relative: str) -> Path | None:
    """Return the shipped file or directory at ``relative``, or ``None`` when there is none.

    The package wins over the repository root. An empty directory counts as missing.
    """
    package_root = _package_root()
    repo_root = package_root.parent.parent
    for root in (package_root, repo_root):
        candidate = root / relative
        if candidate.is_file():
            return candidate
        if candidate.is_dir() and any(candidate.iterdir()):
            return candidate
    return None
