"""The built-in ``fix-reviewed`` pipeline run by the executor (slice 429 D4).

A real temporary git repo, ``commit-to: current`` (no cf, no code host), real fix-context and
commit actions, and scripted dispatch and review actions. The scripted review writes a file
under ``REVIEWS_DIR`` as the real one does, so the tests can see it is never committed.
"""

from __future__ import annotations

import json
import os
import stat
from dataclasses import dataclass, field
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

from squadron.pipeline.actions.commit import CommitAction
from squadron.pipeline.actions.fix_context import FixContextAction
from squadron.pipeline.control_params import RUN_FIRST_HEAD, RUN_IO_DIR, RUN_PRODUCER_ONLY
from squadron.pipeline.executor import ExecutionStatus, PipelineResult, execute_pipeline
from squadron.pipeline.loader import load_pipeline
from squadron.pipeline.models import ActionContext, ActionResult
from squadron.pipeline.producer_only import producer_only_definition, select_producer_step
from squadron.pipeline.state import StateManager
from squadron.review.persistence import REVIEWS_DIR
from tests.conftest import run_test_git

SUMMARY = "keep the last row when parsing"
REVISION_MESSAGE = "fix: revise after review"
REVIEW_FILE = REVIEWS_DIR / "code-review.md"
ISSUE_NUMBER = 301


def _report() -> str:
    report = {
        "summary": SUMMARY,
        "failing_tests": ["tests/test_parser.py::test_last_row"],
        "failed_before_change": True,
        "gates": [{"command": "ruff check", "exit_code": 0}],
    }
    return f"Fixed it.\n{json.dumps(report)}"


@dataclass
class _Scripts:
    """What the scripted agent and reviewer do, and what they saw."""

    verdicts: list[str]
    revision_changes: list[bool] = field(default_factory=lambda: [True, True, True])
    review_params: list[dict[str, object]] = field(default_factory=list)
    revisions_run: int = 0


def _dispatch(scripts: _Scripts) -> AsyncMock:
    async def run(context: ActionContext) -> ActionResult:
        cwd = Path(context.cwd)
        if context.params.get("feedback") is None:
            (cwd / "parser.py").write_text("fixed\n")
        else:
            if scripts.revision_changes[scripts.revisions_run]:
                (cwd / f"revision_{scripts.revisions_run}.py").write_text("revised\n")
            scripts.revisions_run += 1
        return ActionResult(success=True, action_type="dispatch", outputs={"response": _report()})

    return AsyncMock(side_effect=run)


def _review(scripts: _Scripts) -> AsyncMock:
    async def run(context: ActionContext) -> ActionResult:
        scripts.review_params.append(dict(context.params))
        review_file = Path(context.cwd) / REVIEW_FILE
        review_file.parent.mkdir(parents=True, exist_ok=True)
        review_file.write_text(f"review {len(scripts.review_params)}\n")
        verdict = scripts.verdicts[len(scripts.review_params) - 1]
        return ActionResult(success=True, action_type="review", outputs={}, verdict=verdict)

    return AsyncMock(side_effect=run)


def _action(execute: AsyncMock) -> MagicMock:
    action = MagicMock()
    action.execute = execute
    return action


def _commit_count(repo: Path) -> int:
    return int(run_test_git(repo, "rev-list", "--count", "HEAD").strip())


def _subjects(repo: Path, since: str) -> list[str]:
    log = run_test_git(repo, "log", f"{since}..HEAD", "--format=%s", "--reverse")
    return log.strip().splitlines()


@pytest.fixture
def io_dir(tmp_path: Path) -> Path:
    directory = tmp_path / "io"
    directory.mkdir()
    (directory / "issue.md").write_text("The parser drops the last row.\n", encoding="utf-8")
    return directory


async def _run(
    repo: Path,
    scripts: _Scripts,
    io_dir: Path,
    tmp_path: Path,
    *,
    max_revisions: str = "2",
    producer_only: bool = False,
    cf_client: MagicMock | None = None,
) -> PipelineResult:
    definition = load_pipeline("fix-reviewed")
    params: dict[str, object] = {
        "issue": str(ISSUE_NUMBER),
        "issue-file": "issue.md",
        "commit-to": "current",
        "max-revisions": max_revisions,
        RUN_IO_DIR: str(io_dir),
    }
    if producer_only:
        definition = producer_only_definition(definition).definition
        params[RUN_PRODUCER_ONLY] = True
    runs_dir = tmp_path / "runs"
    state = StateManager(runs_dir=runs_dir)
    run_id = state.init_run("fix-reviewed", {})
    checkpoint = MagicMock()
    checkpoint.execute = AsyncMock(
        return_value=ActionResult(success=True, action_type="checkpoint", outputs={})
    )
    return await execute_pipeline(
        definition,
        params,
        resolver=MagicMock(),
        cf_client=cf_client or MagicMock(),
        cwd=str(repo),
        run_id=run_id,
        runs_dir=runs_dir,
        observer=state.observer(run_id),
        _action_registry={
            "fix-context": FixContextAction(),
            "dispatch": _action(_dispatch(scripts)),
            "review": _action(_review(scripts)),
            "commit": CommitAction(),
            "checkpoint": checkpoint,
        },
    )


def _start(repo: Path) -> str:
    return run_test_git(repo, "rev-parse", "HEAD").strip()


async def test_a_passing_first_review_gives_one_fix_commit_and_no_revision(
    temp_git_repo: Path, io_dir: Path, tmp_path: Path
) -> None:
    start = _start(temp_git_repo)
    scripts = _Scripts(verdicts=["PASS"])

    result = await _run(temp_git_repo, scripts, io_dir, tmp_path)

    assert result.status is ExecutionStatus.COMPLETED, result.error
    assert _subjects(temp_git_repo, start) == [f"fix: {SUMMARY}"]
    assert scripts.revisions_run == 0
    assert len(scripts.review_params) == 1


async def test_concerns_then_pass_adds_one_revision_commit_and_the_second_review_covers_both(
    temp_git_repo: Path, io_dir: Path, tmp_path: Path
) -> None:
    start = _start(temp_git_repo)
    scripts = _Scripts(verdicts=["CONCERNS", "PASS"])

    result = await _run(temp_git_repo, scripts, io_dir, tmp_path)

    assert result.status is ExecutionStatus.COMPLETED, result.error
    assert _subjects(temp_git_repo, start) == [f"fix: {SUMMARY}", REVISION_MESSAGE]
    # Both reviews run with the run's first head as the default diff base, so the second
    # one's range <first head>...HEAD holds the fix commit and the revision commit.
    for params in scripts.review_params:
        assert params[RUN_FIRST_HEAD] == start
        assert params["slice"] is None
        assert "diff" not in params
    covered = run_test_git(temp_git_repo, "diff", "--name-only", f"{start}...HEAD").split()
    assert covered == ["parser.py", "revision_0.py"]


async def test_a_revision_that_changes_nothing_makes_no_commit_and_the_loop_goes_on(
    temp_git_repo: Path, io_dir: Path, tmp_path: Path
) -> None:
    start = _start(temp_git_repo)
    scripts = _Scripts(verdicts=["CONCERNS", "CONCERNS", "PASS"], revision_changes=[False, True])

    result = await _run(temp_git_repo, scripts, io_dir, tmp_path)

    assert result.status is ExecutionStatus.COMPLETED, result.error
    assert scripts.revisions_run == 2
    assert _subjects(temp_git_repo, start) == [f"fix: {SUMMARY}", REVISION_MESSAGE]


async def test_exhausted_revisions_pause_as_implement_does(
    temp_git_repo: Path, io_dir: Path, tmp_path: Path
) -> None:
    scripts = _Scripts(verdicts=["FAIL", "FAIL", "FAIL"])

    result = await _run(temp_git_repo, scripts, io_dir, tmp_path)

    assert result.status is ExecutionStatus.PAUSED
    assert result.paused_at == "revise-code"
    assert scripts.revisions_run == 2


async def test_no_commit_stages_a_review_file(
    temp_git_repo: Path, io_dir: Path, tmp_path: Path
) -> None:
    start = _start(temp_git_repo)
    scripts = _Scripts(verdicts=["CONCERNS", "CONCERNS", "PASS"])

    await _run(temp_git_repo, scripts, io_dir, tmp_path)

    committed = run_test_git(temp_git_repo, "log", f"{start}..HEAD", "--name-only", "--format=").split()
    assert committed
    assert not [path for path in committed if path.startswith(REVIEWS_DIR.as_posix())]
    status = run_test_git(temp_git_repo, "status", "--porcelain", "--untracked-files=all")
    assert status.strip() == f"?? {REVIEW_FILE.as_posix()}"


async def test_the_run_makes_no_cf_or_gh_call_under_commit_to_current(
    temp_git_repo: Path,
    io_dir: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    bin_dir = tmp_path / "tripwire"
    bin_dir.mkdir()
    log = tmp_path / "calls.log"
    for name in ("gh", "cf"):
        script = bin_dir / name
        script.write_text(f'#!/bin/sh\necho "{name} $@" >> "{log}"\nexit 127\n')
        script.chmod(script.stat().st_mode | stat.S_IEXEC)
    monkeypatch.setenv("PATH", f"{bin_dir}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.setenv("GH_TOKEN", "")
    cf_client = MagicMock()

    result = await _run(
        temp_git_repo,
        _Scripts(verdicts=["CONCERNS", "PASS"]),
        io_dir,
        tmp_path,
        cf_client=cf_client,
    )

    assert result.status is ExecutionStatus.COMPLETED, result.error
    assert cf_client.method_calls == []
    assert not log.exists() or log.read_text() == ""


def test_producer_only_keeps_the_fix_step_and_strips_the_review() -> None:
    definition = load_pipeline("fix-reviewed")

    assert select_producer_step(definition).step_type == "fix"
    selection = producer_only_definition(definition)

    assert [step.step_type for step in selection.definition.steps] == ["fix"]
    assert "review" not in selection.definition.steps[0].config
    assert selection.skipped == ("revise-code",)


def test_the_plain_fix_pipeline_still_expands_with_no_review() -> None:
    from squadron.pipeline.steps import bootstrap_step_types, get_step_type

    bootstrap_step_types()
    (fix_step,) = load_pipeline("fix").steps

    actions = [action_type for action_type, _ in get_step_type("fix").expand(fix_step)]

    assert actions == ["fix-context", "dispatch", "commit"]


async def test_producer_only_run_stops_at_the_fix_commit_with_no_review_file(
    temp_git_repo: Path, io_dir: Path, tmp_path: Path
) -> None:
    start = _start(temp_git_repo)
    scripts = _Scripts(verdicts=[])

    result = await _run(temp_git_repo, scripts, io_dir, tmp_path, producer_only=True)

    assert result.status is ExecutionStatus.COMPLETED, result.error
    assert _subjects(temp_git_repo, start) == [f"fix: {SUMMARY}"]
    assert scripts.review_params == []
    assert not (temp_git_repo / REVIEW_FILE).exists()
