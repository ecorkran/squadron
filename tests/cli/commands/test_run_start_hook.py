"""When ``sq run`` calls the hook of a background start (slice 482 D3)."""

from __future__ import annotations

import os
from collections.abc import Callable, Iterator
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.cli.background.messages import Message, MessageName
from squadron.cli.background.start_hook import StartHook
from squadron.pipeline.executor import ExecutionStatus, PipelineResult
from squadron.pipeline.owned_record import RunOwner
from squadron.pipeline.run_lock import RunLockHeldError, project_run_lock
from squadron.pipeline.start_failure_kind import StartFailureKind
from squadron.pipeline.state import RunState, StateManager
from tests.cli.background.fake_launcher import FakeLauncher

_RUN = "squadron.cli.commands.run"
RUN = "background-run"
LOG = "/runs/background-run.log"
PIPELINES = {
    "talk": "description: d\nparams: {}\n"
    "steps:\n  - dispatch:\n      name: ask\n      model: gpt54\n      prompt: hello\n",
    "locked": 'description: d\nparams: {}\nsteps:\n  - branch:\n      op: enter\n      slice: "1"\n',
}
READY, STARTED, FAILED = MessageName.READY, MessageName.STARTED, MessageName.FAILED


class WatchingLauncher(FakeLauncher):
    """Keeps the run's record as it is at each message; *before_go* runs after ``ready``."""

    def __init__(self, *, present: bool = True, before_go: Callable[[], object] = lambda: None) -> None:
        super().__init__(present=present)
        self.records: dict[MessageName, RunState | None] = {}
        self._before_go = before_go

    def send(self, message: Message) -> None:
        super().send(message)
        manager = StateManager()
        self.records[message.name] = manager.load(RUN) if manager.has_record(RUN) else None

    def wait_for_go(self) -> bool:
        self._before_go()
        return super().wait_for_go()


@pytest.fixture
def executed(temp_git_repo: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[AsyncMock]:
    """A project with the pipelines, whose execution is this mock."""
    directory = temp_git_repo / "project-documents" / "user" / "pipelines"
    directory.mkdir(parents=True)
    for name, text in PIPELINES.items():
        (directory / f"{name}.yaml").write_text(text)
    monkeypatch.chdir(temp_git_repo)
    monkeypatch.setenv("OPENAI_API_KEY", "not-a-key")
    result = PipelineResult("talk", ExecutionStatus.COMPLETED, [])
    with (
        patch(f"{_RUN}._check_cf"),
        patch(f"{_RUN}.execute_pipeline", AsyncMock(return_value=result)) as execute,
    ):
        yield execute


def _failed_run(pipeline: str = "talk") -> None:
    manager = StateManager()
    manager.init_run(pipeline, {}, run_id=RUN, working_directory=str(Path.cwd()))
    manager.finalize(RUN, PipelineResult(pipeline, ExecutionStatus.FAILED, []))


def _record() -> bytes:
    return (StateManager().runs_dir / f"{RUN}.json").read_bytes()


def _start(launcher: FakeLauncher, *arguments: str) -> int:
    hook = StartHook(launcher, RUN, LOG)
    return CliRunner().invoke(app, ["run", *arguments], obj=hook).exit_code


def _failure_kind(launcher: FakeLauncher) -> object:
    assert launcher.names[-1] is FAILED
    failure = launcher.messages[-1].failure
    assert failure is not None
    return failure["kind"]


def test_a_new_run_is_recorded_between_ready_and_started(executed: AsyncMock) -> None:
    launcher = WatchingLauncher()
    assert _start(launcher, "talk") == 0
    assert launcher.names == [READY, STARTED]
    assert launcher.records[READY] is None
    recorded = launcher.records[STARTED]
    assert recorded is not None and recorded.owner is not None
    assert recorded.owner.pid == os.getpid()
    assert recorded.log_path == LOG
    assert launcher.closed
    executed.assert_awaited_once()


def test_a_resume_is_claimed_between_ready_and_started(executed: AsyncMock) -> None:
    _failed_run()
    launcher = WatchingLauncher()
    assert _start(launcher, "--resume", RUN) == 0
    assert launcher.names == [READY, STARTED]
    old, claimed = launcher.records[READY], launcher.records[STARTED]
    assert old is not None and (old.status, old.log_path) == ("failed", None)
    assert claimed is not None and (claimed.status, claimed.log_path) == ("running", LOG)
    assert claimed.owner is not None and claimed.owner.pid == os.getpid()
    executed.assert_awaited_once()


@pytest.mark.usefixtures("executed")
def test_everything_the_record_needs_is_read_before_ready() -> None:
    read: list[str] = []
    launcher = WatchingLauncher(before_go=lambda: read.append("ready"))

    def reading(name: str, value: object) -> MagicMock:
        return MagicMock(side_effect=lambda *_: (read.append(name), value)[1])

    with (
        patch(f"{_RUN}.record_first_head", reading("head", None)),
        patch(f"{_RUN}.project_root_to_record", reading("root", "/project")),
        patch(f"{_RUN}.heartbeat_interval_s", reading("interval", 30)),
    ):
        assert _start(launcher, "talk") == 0
    assert sorted(read[:-1]) == ["head", "interval", "root"]
    assert read[-1] == "ready"


@pytest.mark.usefixtures("executed")
@pytest.mark.parametrize("resume", [False, True])
def test_the_run_lock_is_held_at_ready(resume: bool) -> None:
    if resume:
        _failed_run("locked")
    held: list[bool] = []

    def try_lock() -> None:
        with pytest.raises(RunLockHeldError), project_run_lock(os.getcwd()):
            pass
        held.append(True)

    launcher = WatchingLauncher(before_go=try_lock)
    assert _start(launcher, *(["--resume", RUN] if resume else ["locked"])) == 0
    assert held == [True]


def test_without_the_launcher_a_new_run_is_not_recorded(executed: AsyncMock) -> None:
    launcher = WatchingLauncher(present=False)
    assert _start(launcher, "talk") == 1
    assert launcher.names == [READY, FAILED]
    assert _failure_kind(launcher) == StartFailureKind.START_FAILED
    assert not StateManager().has_record(RUN)
    executed.assert_not_awaited()


def test_without_the_launcher_a_run_to_resume_is_unchanged(executed: AsyncMock) -> None:
    _failed_run()
    before = _record()
    launcher = WatchingLauncher(present=False)
    assert _start(launcher, "--resume", RUN) == 1
    assert launcher.names == [READY, FAILED]
    assert _record() == before
    executed.assert_not_awaited()


def test_an_id_taken_after_go(executed: AsyncMock) -> None:
    launcher = WatchingLauncher(before_go=_failed_run)
    assert _start(launcher, "talk") == 1
    assert launcher.names == [READY, FAILED]
    assert _failure_kind(launcher) == StartFailureKind.RUN_EXISTS
    executed.assert_not_awaited()


def test_a_claim_refused_after_go(executed: AsyncMock) -> None:
    _failed_run()
    launcher = WatchingLauncher(before_go=lambda: StateManager().claim(RUN, RunOwner.current(30)))
    assert _start(launcher, "--resume", RUN) == 1
    assert launcher.names == [READY, FAILED]
    assert _failure_kind(launcher) == StartFailureKind.RUN_LIVE
    executed.assert_not_awaited()
