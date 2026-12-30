"""Which Python files are test-side, judged at one commit's config (slice 422 D4; moved in 428).

Test-side is the project's own ``testpaths`` when it sets them, else the default test
directories and file patterns. Grading uses it to find the start commit's test files, and
suppression counting uses it to split a diff by file side.
"""

from __future__ import annotations

import fnmatch
import tomllib
from functools import lru_cache
from pathlib import PurePosixPath
from typing import Any

from squadron.benchmark.python_tree_files import PYPROJECT_NAME, harness_failure

_DEFAULT_TEST_DIRS = ("tests", "test")
_DEFAULT_TEST_FILE_PATTERNS = ("test_*.py", "*_test.py", "conftest.py")


@lru_cache(maxsize=1)  # is_test_side asks once per changed path, always about the same text
def _configured_testpaths(pyproject_text: str | None) -> tuple[str, ...] | None:
    """``[tool.pytest.ini_options] testpaths`` from the project's config text, if set.

    An unparseable config is a ``HarnessFailure``: guessing the default test-side rules
    could classify files in a way the project never meant.
    """
    if pyproject_text is None:
        return None
    try:
        data = tomllib.loads(pyproject_text)
    except tomllib.TOMLDecodeError as exc:
        raise harness_failure(f"{PYPROJECT_NAME} does not parse: {exc}") from exc
    testpaths: Any = data.get("tool", {}).get("pytest", {}).get("ini_options", {}).get("testpaths")
    if isinstance(testpaths, str):
        return tuple(testpaths.split())
    if isinstance(testpaths, list):
        return tuple(str(entry) for entry in testpaths)  # pyright: ignore[reportUnknownVariableType, reportUnknownArgumentType]
    return None


def _under(path: str, directory: str) -> bool:
    base = directory.strip().rstrip("/").removeprefix("./")
    return path == base or path.startswith(f"{base}/") or fnmatch.fnmatch(path, base)


def _default_test_side(path: str) -> bool:
    pure = PurePosixPath(path)
    if any(fnmatch.fnmatch(pure.name, pattern) for pattern in _DEFAULT_TEST_FILE_PATTERNS):
        return True
    return any(part in _DEFAULT_TEST_DIRS for part in pure.parts[:-1])


def is_test_side(pyproject_text: str | None, path: str) -> bool:
    """Under the project's ``testpaths`` when set, else by the default patterns and dirs."""
    testpaths = _configured_testpaths(pyproject_text)
    if testpaths is None:
        return _default_test_side(path)
    return any(_under(path, testpath) for testpath in testpaths)


def is_test_source(path: str) -> bool:
    """Whether a test-side ``path`` is source code (as opposed to test data)."""
    return path.endswith(".py")
