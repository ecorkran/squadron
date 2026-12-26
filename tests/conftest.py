"""Shared pytest fixtures for the squadron test suite."""

from __future__ import annotations

import dataclasses
import importlib
import logging
import os
import subprocess
import time
from collections.abc import Iterator
from pathlib import Path
from unittest.mock import patch

import pytest

from squadron.config import Settings
from squadron.config.keys import CONFIG_KEYS
from squadron.review.default_reviewer import CODE_REVIEW_MODEL
from tests import _hermetic
from tests._sharding import parse_shard
from tests.stats.repo_support import StatsRepo


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption("--shard", metavar="INDEX/COUNT", help="run one share of the suite, such as 1/2")


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    """Keep only the tests of this machine's ``--shard``."""
    text = config.getoption("--shard")
    if text is None:
        return
    try:
        shard = parse_shard(text)
    except ValueError as exc:
        raise pytest.UsageError(str(exc)) from exc
    kept = [item for item in items if shard.takes(item.nodeid)]
    config.hook.pytest_deselected(items=[item for item in items if not shard.takes(item.nodeid)])
    items[:] = kept


@pytest.fixture(scope="session")
def hermetic_git_config(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """The git config that stands in for the host's global config, written once."""
    return _hermetic.write_git_config(tmp_path_factory.mktemp("hermetic") / "gitconfig")


@pytest.fixture(autouse=True)
def hermetic_environment(
    request: pytest.FixtureRequest,
    tmp_path_factory: pytest.TempPathFactory,
    monkeypatch: pytest.MonkeyPatch,
    hermetic_git_config: Path,
) -> None:
    """Give every test pinned machine state instead of the developer's (issue #47).

    A test that needs a different value sets it itself with ``monkeypatch``;
    autouse fixtures run first, so the test's value wins. ``host_cf`` tests get
    the real home back, because they run the real ``cf`` against its registry.
    """
    if request.node.get_closest_marker("host_cf"):
        home = _hermetic.REAL_HOME
    else:
        # A fresh directory beside tmp_path, not inside it: tests that list
        # tmp_path must not find a home directory there.
        home = tmp_path_factory.mktemp("home")
        for var in _hermetic.HOME_BYPASS_ENV_VARS:
            monkeypatch.delenv(var, raising=False)
    monkeypatch.setenv("HOME", str(home))

    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(hermetic_git_config))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("TZ", _hermetic.PINNED_TZ)
    time.tzset()
    monkeypatch.setenv("COLUMNS", _hermetic.PINNED_COLUMNS)

    for var in _hermetic.credential_env_vars() | set(_hermetic.SCRUBBED_ENV_VARS):
        monkeypatch.delenv(var, raising=False)
    for var in [v for v in os.environ if v.startswith(_hermetic.SCRUBBED_ENV_PREFIXES)]:
        monkeypatch.delenv(var)

    # CliRunner runs the root callback with cwd at the repo root; the checkout's
    # .env must not reach tests. The real loader is covered by its own test.
    cli_app_module = importlib.import_module("squadron.cli.app")
    monkeypatch.setattr(cli_app_module, "_load_env_file", lambda: None)


@pytest.fixture
def user_config_dir(tmp_path: Path) -> Path:
    """Temporary directory standing in for ``~/.config/squadron/``."""
    config_dir = tmp_path / "user_config" / ".config" / "squadron"
    config_dir.mkdir(parents=True)
    return config_dir


@pytest.fixture
def project_dir(tmp_path: Path) -> Path:
    """Temporary directory standing in for a project root."""
    proj = tmp_path / "project"
    proj.mkdir()
    return proj


@pytest.fixture
def patch_config_paths(user_config_dir: Path, project_dir: Path):
    """Redirect both user and project config paths to temp files.

    Applies across ``squadron.config.manager`` and every CLI command module
    that imports the path helpers directly.
    """
    user_file = user_config_dir / "config.toml"
    project_file = project_dir / ".squadron.toml"

    targets = [
        "squadron.config.manager.user_config_path",
        "squadron.cli.commands.config.user_config_path",
    ]
    project_targets = [
        "squadron.config.manager.project_config_path",
        "squadron.cli.commands.config.project_config_path",
    ]

    patches = [patch(t, return_value=user_file) for t in targets]
    patches += [patch(t, return_value=project_file) for t in project_targets]

    for p in patches:
        p.start()
    yield {"user": user_file, "project": project_file}
    for p in patches:
        p.stop()


@pytest.fixture
def test_settings() -> Settings:
    """Settings instance with test defaults, ignoring any .env file on disk."""
    return Settings(
        _env_file=None,  # type: ignore[call-arg]
        anthropic_api_key="test-api-key",
        log_level="DEBUG",
        log_format="text",
    )


@pytest.fixture(autouse=True)
def implement_dispatch_left_commits() -> Iterator[None]:
    """Stand in for git: an implement dispatch in a test repo-less run left commits.

    squadron.dispatch-branch-work counts real commits on the slice branch; pipeline
    tests with mocked dispatch have no such branch. Its own tests override this
    fixture by name.
    """
    with patch(
        "squadron.events.builtin.dispatch_branch_work.DispatchBranchWorkAction._count_work",
        return_value=("slice-branch", 1, "main"),
    ):
        yield


@pytest.fixture(autouse=True)
def implement_dispatch_left_no_blocked_markers() -> Iterator[None]:
    """Stand in for the task files: an implement dispatch in a test run left no BLOCKED lines.

    squadron.blocked-tasks reads the slice's task files through cf; pipeline tests with a
    mocked dispatch have neither. Its own tests override this fixture by name.
    """
    with patch(
        "squadron.events.builtin.blocked_tasks.BlockedTasksAction._read_markers",
        return_value=(),
    ):
        yield


@pytest.fixture(autouse=True)
def restore_agent_logger_state() -> Iterator[None]:
    """Undo the global logger mutation ``sq review -v`` performs.

    ``_configure_agent_logging`` raises the level on ``squadron.providers`` (and
    siblings) and attaches a stderr handler, process-wide and permanently. In a
    test run that leaks: any later test asserting on captured records from those
    loggers sees a level that an earlier CLI invocation set, and fails for a
    reason that has nothing to do with the code under test.
    """
    names = ("squadron.providers", "squadron.tools", "squadron.review")
    saved = [
        (logging.getLogger(n), logging.getLogger(n).level, list(logging.getLogger(n).handlers))
        for n in names
    ]
    try:
        yield
    finally:
        for logger, level, handlers in saved:
            logger.setLevel(level)
            logger.handlers[:] = handlers


def run_test_git(repo: Path, *args: str) -> str:
    """Run git in a test repo, failing the test on a non-zero exit; returns stdout."""
    completed = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, check=True)
    return completed.stdout


@pytest.fixture
def temp_git_repo(tmp_path: Path) -> Path:
    """A throwaway repo on ``main`` with one commit (slice 196).

    Branch and commit tests run against this, never the project checkout. Identity and
    the default branch come from the hermetic git config.
    """
    repo = tmp_path / "repo"
    repo.mkdir()
    run_test_git(repo, "init", "-q", "-b", "main")
    (repo / "README.md").write_text("init\n")
    run_test_git(repo, "add", "README.md")
    run_test_git(repo, "commit", "-q", "-m", "init")
    return repo


@pytest.fixture
def changed_repo(temp_git_repo: Path, patch_config_paths: dict[str, Path]) -> Path:
    """A repository whose last commit adds the file the recorded ``/code-review`` run cites."""
    (temp_git_repo / "totals.py").write_text("".join(f"line_{n} = {n}\n" for n in range(1, 21)))
    run_test_git(temp_git_repo, "add", "-A")
    run_test_git(temp_git_repo, "commit", "-q", "-m", "change")
    return temp_git_repo


@pytest.fixture
def stats_repo(tmp_path: Path) -> StatsRepo:
    """An empty repo on ``main`` for the effort-report tests; they add commits with chosen dates."""
    return StatsRepo(tmp_path / "repo")


@pytest.fixture
def conventions_injected(monkeypatch: pytest.MonkeyPatch) -> None:
    """Turn ``review.inject_conventions`` on, for tests of the conventions-file injection."""
    key = "review.inject_conventions"
    monkeypatch.setitem(CONFIG_KEYS, key, dataclasses.replace(CONFIG_KEYS[key], default=True))


@pytest.fixture(autouse=True)
def no_installed_guide_rules(monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep this checkout's own installed guide rules out of reviews run by tests."""
    monkeypatch.setattr("squadron.review.rules.GUIDE_RULES_DIR", "no-guide-rules-in-tests")


@pytest.fixture
def single_reviewer_code_default() -> Iterator[None]:
    """Keep a code review that names no model on a single reviewer.

    For tests that mock the single-model review call, which the default recipe does not reach.
    The default itself is covered in ``tests/review/test_default_reviewer.py``.
    """
    with patch("squadron.review.default_reviewer.CODE_REVIEW_RECIPE", CODE_REVIEW_MODEL):
        yield
