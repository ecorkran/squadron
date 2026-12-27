"""The decorator of a review command, and the start it makes in its worker (slice 484 D1, D2).

A small command stands for the review commands, and a fake launcher for the caller.
"""

from __future__ import annotations

import fcntl
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

import pytest
import typer
from typer.core import TyperCommand
from typer.testing import CliRunner, Result

from squadron.cli.background.messages import Description, MessageName
from squadron.cli.background.start_failure import StartFailure
from squadron.cli.background.start_hook import StartHook
from squadron.cli.commands import review_progress
from squadron.cli.commands.review import ResolvedReviewer, SingleModel
from squadron.cli.commands.review_background import background_review
from squadron.cli.commands.review_progress import (
    current_review_job,
    mark_started,
    note_end,
    note_failed,
    review_start,
)
from squadron.cli.current_context import ContextCommand, running
from squadron.pipeline.background_review import (
    CREATE_LOCK_NAME,
    BackgroundReview,
    BackgroundReviewStore,
    PostState,
    ReviewType,
)
from squadron.pipeline.review_job import ReviewFailureKind
from squadron.pipeline.start_failure_kind import StartFailureKind
from tests.cli.background.fake_launcher import FakeLauncher
from tests.pipeline.review_record_support import make_live, make_stale, review_record

REVIEW_ID = "review-20261225-slice-00000001"
REVIEWER = ResolvedReviewer("fast", SingleModel("m", "sdk", True, None, None), (("fast", "sdk"),))


@dataclass
class Command:
    """A review command that does what the test gives it, and what became of it."""

    body: Callable[[str], None]
    launcher: FakeLauncher = field(default_factory=FakeLauncher)
    store: BackgroundReviewStore = field(default_factory=BackgroundReviewStore)

    @property
    def log(self) -> Path:
        return self.store.records_dir / f"{REVIEW_ID}.log"

    def run(self, *arguments: str, worker: bool = True) -> Result:
        app = typer.Typer()

        @app.command(cls=ContextCommand)
        @background_review(ReviewType.SLICE)
        def review(
            target: str = typer.Argument(help="What to review"),
            rounds: int = typer.Option(1, "--rounds", min=1, help="How often"),
            background: bool = typer.Option(False, "--background"),
        ) -> None:
            """Review something."""
            self.body(target)

        hook = None
        if worker:
            self.log.parent.mkdir(parents=True, exist_ok=True)
            self.log.touch()
            hook = StartHook(self.launcher, REVIEW_ID, str(self.log))
        return CliRunner().invoke(app, list(arguments), obj=hook)

    @property
    def record(self) -> BackgroundReview:
        return self.store.load(REVIEW_ID)

    @property
    def reported(self) -> dict[str, object]:
        """The failure that the launcher was told of."""
        failure = self.launcher.messages[-1].failure
        assert self.launcher.names[-1] is MessageName.FAILED and failure is not None
        return failure


def _started(target: str, *, named: bool = True, post: bool = False) -> None:
    start = review_start(ReviewType.SLICE, target, named=named, directory=".", post=post)
    mark_started(start, REVIEWER)


def _raises(error: BaseException) -> Callable[[str], None]:
    def body(_: str) -> None:
        raise error

    return body


@pytest.fixture(autouse=True)
def signed_in(monkeypatch: pytest.MonkeyPatch) -> list[tuple[str, str]]:
    """Every profile can sign in; returns the ones that were asked about."""
    asked: list[tuple[str, str]] = []
    monkeypatch.setattr(review_progress, "check_profile", lambda *args: asked.append(args))
    return asked


class TestTheDecorator:
    @pytest.mark.parametrize("worker", [False, True])
    @pytest.mark.parametrize(
        ("body", "code"),
        [
            (lambda _: None, 0),
            (_raises(typer.Exit(2)), 2),
            (_raises(StartFailure(StartFailureKind.TARGET_NOT_FOUND, "no")), 1),
            (_raises(typer.BadParameter("bad")), 2),
        ],
    )
    def test_the_exit_code_is_that_of_the_command(
        self, body: Callable[[str], None], code: int, worker: bool
    ) -> None:
        assert Command(body).run("484", worker=worker).exit_code == code

    def test_any_other_exception_comes_through(self) -> None:
        error = RuntimeError("broken")
        assert Command(_raises(error)).run("484").exception is error

    @pytest.mark.parametrize("worker", [False, True])
    def test_options_help_and_usage_errors(self, worker: bool) -> None:
        targets: list[str] = []
        command = Command(targets.append)
        shown = command.run("--help", worker=worker)
        assert shown.exit_code == 0
        assert all(text in shown.output for text in ("Review something.", "--rounds", "--background"))
        for arguments in ([], ["484", "--rounds", "0"], ["484", "--nosuch"]):
            assert command.run(*arguments, worker=worker).exit_code == 2
        assert targets == []
        assert command.run("484", "--rounds", "2", worker=worker).exit_code == 0
        assert targets == ["484"]

    @pytest.mark.usefixtures("no_worker")
    def test_a_foreground_review_records_nothing(self) -> None:
        command = Command(_started)
        assert command.run("484", worker=False).exit_code == 0
        assert not command.store.records_dir.exists()

    def test_the_worker_has_the_option_too_and_does_not_start_another(self) -> None:
        targets: list[str] = []
        assert Command(targets.append).run("484", "--background").exit_code == 0
        assert targets == ["484"]

    @pytest.mark.parametrize(
        ("error", "kind", "message"),
        [
            (StartFailure(StartFailureKind.CF_FAILED, "no"), "cf_failed", "no"),
            (typer.BadParameter("bad"), "invalid_parameter", "Invalid value: bad"),
        ],
    )
    def test_a_failure_before_the_start_is_reported(
        self, error: Exception, kind: str, message: str
    ) -> None:
        command = Command(_raises(error))
        command.run("484")
        assert (command.reported["kind"], command.reported["message"]) == (kind, message)
        assert not command.store.has_record(REVIEW_ID)

    def test_a_target_that_is_known_is_reported_with_the_failure(self) -> None:
        def body(target: str) -> None:
            review_start(ReviewType.SLICE, target, named=True, directory=".")
            raise StartFailure(StartFailureKind.MISSING_PARAMETER, "--against")

        command = Command(body)
        command.run("484")
        assert command.launcher.messages[-1].description == Description(
            {"type": "slice", "target": "484"}, str(Path.cwd())
        )


class TestTheEnd:
    def _run(self, then: Callable[[], None]) -> BackgroundReview:
        def body(target: str) -> None:
            _started(target)
            then()

        command = Command(body)
        command.run("484")
        assert command.launcher.names == [MessageName.READY, MessageName.STARTED]
        return command.record

    def test_a_command_that_reached_its_end(self) -> None:
        record = self._run(note_end)
        assert (record.status, record.failure) == ("completed", None)

    @pytest.mark.parametrize(
        ("error", "kind", "message"),
        [
            (StartFailure(StartFailureKind.GIT_FAILED, "no fetch"), "git_failed", "no fetch"),
            (RuntimeError("broken"), None, "RuntimeError: broken"),
            (KeyboardInterrupt(), None, "KeyboardInterrupt: "),
            (typer.Exit(1), None, "the review ended early and wrote nothing"),
        ],
    )
    def test_what_ends_the_command_is_recorded(
        self, error: BaseException, kind: str | None, message: str
    ) -> None:
        def fail() -> None:
            raise error

        record = self._run(fail)
        assert record.status == "failed" and record.failure is not None
        assert (record.failure.kind, record.failure.message) == (kind, message)

    def test_a_plain_exit_gives_the_end_of_the_log(self) -> None:
        def fail() -> None:
            path = BackgroundReviewStore().records_dir / f"{REVIEW_ID}.log"
            path.write_text("".join(f"line {number}\n" for number in range(1, 31)))
            raise typer.Exit(1)

        failure = self._run(fail).failure
        assert failure is not None
        assert failure.message.splitlines() == [f"line {number}" for number in range(11, 31)]

    def test_a_kind_that_was_noted_counts_before_the_exit(self) -> None:
        def fail() -> None:
            note_failed(ReviewFailureKind.PROVIDER_ERROR, "overloaded")
            raise typer.Exit(1)

        failure = self._run(fail).failure
        assert failure is not None
        assert (failure.kind, failure.message) == ("provider_error", "overloaded")


class TestMarkStarted:
    def test_the_order(self, monkeypatch: pytest.MonkeyPatch, signed_in: list[tuple[str, str]]) -> None:
        steps: list[str] = []

        def note[**P, R](owner: object, name: str, step: str) -> None:
            original: Callable[P, R] = getattr(owner, name)

            def noting(*args: P.args, **kwargs: P.kwargs) -> R:
                steps.append(step)
                return original(*args, **kwargs)

            monkeypatch.setattr(owner, name, noting)

        note(review_progress, "check_profile", "credentials")
        note(review_progress, "heartbeat_interval_s", "interval")
        note(review_progress, "checkout_root", "root")
        note(StartHook, "ready_blocking", "ready")
        note(BackgroundReviewStore, "create", "record")
        note(review_progress.ReviewJob, "start", "heartbeat")
        note(StartHook, "started", "started")

        def body(target: str) -> None:
            _started(target)
            assert current_review_job() is not None
            steps.append("review")

        Command(body).run("484")
        assert steps == [
            "credentials",
            "interval",
            "root",
            "ready",
            "record",
            "heartbeat",
            "started",
            "review",
        ]
        assert signed_in == [("sdk", "model 'fast'")]

    def test_the_record(self) -> None:
        command = Command(lambda target: _started(target, named=False, post=True))
        command.run("a.md")
        record = command.record
        assert (record.review_type, record.target, record.named) == (ReviewType.SLICE, "a.md", False)
        assert (record.model, record.log_path) == ("fast", str(command.log))
        assert record.working_directory == str(Path.cwd())
        assert record.project_root == str(Path.cwd())
        # It was pending until the review ended.
        assert record.post is PostState.NOT_POSTED
        assert record.owner is not None and record.owner.heartbeat_interval_s == 30

    def test_every_profile_is_checked(self, signed_in: list[tuple[str, str]]) -> None:
        reviewer = ResolvedReviewer("pair", REVIEWER.runs, (("a", "openai"), (None, "sdk")))

        def body(target: str) -> None:
            start = review_start(ReviewType.SLICE, target, named=True, directory=".")
            mark_started(start, reviewer)

        Command(body).run("484")
        assert signed_in == [("openai", "model 'a'"), ("sdk", "the review")]

    def test_a_second_call_does_nothing(self, signed_in: list[tuple[str, str]]) -> None:
        def body(target: str) -> None:
            _started(target)
            _started(target)
            note_end()

        command = Command(body)
        assert command.run("484").exit_code == 0
        assert command.launcher.names == [MessageName.READY, MessageName.STARTED]
        assert len(signed_in) == 1 and command.record.status == "completed"

    def test_a_launcher_that_is_gone(self) -> None:
        command = Command(_started, launcher=FakeLauncher(present=False))
        assert command.run("484").exit_code == 1
        assert not command.store.has_record(REVIEW_ID)

    def test_a_target_that_is_being_reviewed(self) -> None:
        store = BackgroundReviewStore()
        root = str(Path.cwd())
        other, _ = make_live(store, review_record(store, project_root=root))
        command = Command(_started)
        assert command.run("484").exit_code == 1
        owner = store.load(other).owner
        assert owner is not None
        assert command.reported == {
            "kind": "review_running",
            "message": f"Review '{other}' of the same target is still running under pid "
            f"{owner.pid} on {owner.hostname}. To wait for it: sq runs wait {other}",
            "holder": {"pid": owner.pid, "run_id": other},
            "paused_run": None,
        }
        assert not store.has_record(REVIEW_ID)

    def test_a_stale_review_in_the_way_can_be_pruned(self) -> None:
        store = BackgroundReviewStore()
        other = make_stale(store, review_record(store, project_root=str(Path.cwd())))
        command = Command(_started)
        command.run("484")
        assert command.reported["kind"] == "review_running"
        message = str(command.reported["message"])
        assert "End the process first" in message
        assert message.endswith(f"sq runs prune {other} --yes")

    def test_a_lock_that_stays_held(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr("squadron.pipeline.background_review.CREATE_WAIT_S", 0.05)
        store = BackgroundReviewStore()
        store.records_dir.mkdir(parents=True)
        command = Command(_started)
        with (store.records_dir / CREATE_LOCK_NAME).open("a") as held:
            fcntl.flock(held, fcntl.LOCK_EX)
            assert command.run("484").exit_code == 1
        assert command.reported["kind"] == "start_failed"
        assert not store.has_record(REVIEW_ID)

    def test_a_record_that_cannot_be_written(self, monkeypatch: pytest.MonkeyPatch) -> None:
        def full(*_: object) -> None:
            raise OSError("no space left on device")

        monkeypatch.setattr(BackgroundReviewStore, "create", full)
        command = Command(_started)
        assert command.run("484").exit_code == 1
        assert command.reported["kind"] == "start_failed"
        assert "no space left on device" in str(command.reported["message"])


def test_without_a_hook_there_is_no_start() -> None:
    with running(typer.Context(TyperCommand("sq"))):
        assert review_start(ReviewType.CODE, "484", named=True, directory=".") is None
        mark_started(None, REVIEWER)
        assert current_review_job() is None
