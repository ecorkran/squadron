"""The hook through which a background worker reports its start (slice 482 D3, D4)."""

from __future__ import annotations

import asyncio
import inspect
import sys
import threading

import pytest
import typer
from typer.testing import CliRunner, Result

from squadron.cli.background.messages import Description, Message, MessageName
from squadron.cli.background.start_failure import StartFailure, printed_failure
from squadron.cli.background.start_hook import (
    StartHook,
    current_start_hook,
    report_start_failure,
    reports_start_failure,
)
from squadron.cli.current_context import ContextCommand
from squadron.pipeline.start_failure_kind import StartFailureKind
from tests.cli.background.fake_launcher import FakeLauncher

FAILURE = StartFailure(StartFailureKind.CHECKOUT_LOCKED, "locked", 2, holder={"pid": 7, "run_id": None})


def _hook(launcher: FakeLauncher) -> StartHook:
    return StartHook(launcher, "run-1", "/runs/run-1.log")


class TestStartHook:
    def test_ready_then_started(self) -> None:
        launcher = FakeLauncher()
        hook = _hook(launcher)
        asyncio.run(hook.ready())
        hook.started()
        assert launcher.names == [MessageName.READY, MessageName.STARTED]
        assert launcher.closed

    def test_only_the_first_failure_is_sent(self) -> None:
        launcher = FakeLauncher()
        hook = _hook(launcher)
        hook.failed(FAILURE)
        hook.failed(StartFailure(StartFailureKind.START_FAILED, "later"))
        assert launcher.messages == [Message(MessageName.FAILED, FAILURE.document())]
        assert FAILURE.document() == {
            "kind": "checkout_locked",
            "message": "locked",
            "holder": {"pid": 7, "run_id": None},
            "paused_run": None,
        }

    def test_no_failure_is_sent_after_started(self) -> None:
        launcher = FakeLauncher()
        hook = _hook(launcher)
        hook.started()
        hook.failed(FAILURE)
        assert launcher.names == [MessageName.STARTED]

    def test_a_launcher_gone_before_go_is_a_failure(self) -> None:
        hook = _hook(FakeLauncher(present=False))
        with pytest.raises(StartFailure) as raised:
            asyncio.run(hook.ready())
        assert raised.value.kind is StartFailureKind.START_FAILED

    def test_the_blocking_form(self) -> None:
        launcher = FakeLauncher()
        _hook(launcher).ready_blocking()
        assert launcher.messages == [Message(MessageName.READY)]
        with pytest.raises(StartFailure):
            _hook(FakeLauncher(present=False)).ready_blocking()

    def test_a_description_goes_with_ready_and_with_failed(self) -> None:
        launcher = FakeLauncher()
        hook = _hook(launcher)
        hook.describe({"type": "code", "target": "1"}, "/first")
        hook.describe({"type": "code", "target": "2"}, "/second")
        hook.ready_blocking()
        hook.failed(FAILURE)
        latest = Description({"type": "code", "target": "2"}, "/second")
        assert launcher.messages == [
            Message(MessageName.READY, description=latest),
            Message(MessageName.FAILED, FAILURE.document(), latest),
        ]

    def test_waiting_for_go_leaves_the_event_loop_free(self) -> None:
        go = threading.Event()

        class Waiting(FakeLauncher):
            def wait_for_go(self) -> bool:
                return go.wait(10)

        async def scenario() -> None:
            waiting = asyncio.create_task(_hook(Waiting()).ready())
            await asyncio.sleep(0)
            go.set()  # reached only when ready() does not block the loop
            await waiting

        asyncio.run(scenario())


def _app() -> typer.Typer:
    app = typer.Typer()

    @app.callback()
    def root() -> None: ...

    @app.command(cls=ContextCommand)
    @reports_start_failure({typer.BadParameter: StartFailureKind.INVALID_PARAMETER})
    def act(
        what: str = typer.Argument(..., help="What to do"),
        count: int = typer.Option(1, "--count", help="How often"),
    ) -> None:
        class Narrower(typer.BadParameter): ...

        errors: dict[str, Exception] = {
            "start-failure": FAILURE,
            "bad-parameter": typer.BadParameter("no such thing"),
            "narrower": Narrower("a subclass"),
            "exit": typer.Exit(3),
            "runtime": RuntimeError("boom"),
            "value": ValueError("boom"),
            "os": OSError("boom"),
        }
        if what in errors:
            raise errors[what]
        if what == "lets-through":
            exc = KeyError("odd")
            report_start_failure(StartFailureKind.INVALID_PIPELINE, exc)
            raise exc
        hook = current_start_hook()
        print(f"{what} {count} {None if hook is None else hook.run_id}")

    return app


def _invoke(*arguments: str, launcher: FakeLauncher | None = None) -> Result:
    obj = None if launcher is None else _hook(launcher)
    return CliRunner().invoke(_app(), list(arguments), obj=obj)


class TestDecoratedCommand:
    def test_the_command_finds_its_hook(self) -> None:
        assert current_start_hook() is None  # no context at all
        assert _invoke("act", "x").output == "x 1 None\n"
        assert _invoke("act", "x", "--count", "2", launcher=FakeLauncher()).output == "x 2 run-1\n"

    @pytest.mark.parametrize(
        ("arguments", "code"),
        [
            (("act", "--help"), 0),
            (("act",), 2),
            (("act", "x", "--count", "many"), 2),
            (("act", "x", "--nope"), 2),
            (("act", "bad-parameter"), 2),
            (("act", "narrower"), 2),
            (("act", "start-failure"), 2),
            (("act", "exit"), 3),
            (("act", "runtime"), 1),
            (("act", "lets-through"), 1),
        ],
    )
    def test_output_and_exit_code_do_not_depend_on_the_hook(
        self, arguments: tuple[str, ...], code: int
    ) -> None:
        plain = _invoke(*arguments)
        hooked = _invoke(*arguments, launcher=FakeLauncher())
        assert (plain.exit_code, plain.output) == (hooked.exit_code, hooked.output)
        assert plain.exit_code == code
        assert type(plain.exception) is type(hooked.exception)

    def test_help_still_lists_the_options(self) -> None:
        assert "--count" in _invoke("act", "--help").output

    @pytest.mark.parametrize(
        ("what", "kind", "message"),
        [
            ("start-failure", "checkout_locked", "locked"),
            ("bad-parameter", "invalid_parameter", "Invalid value: no such thing"),
            ("lets-through", "invalid_pipeline", "'odd'"),
        ],
    )
    def test_failures_are_reported(self, what: str, kind: str, message: str) -> None:
        launcher = FakeLauncher()
        _invoke("act", what, launcher=launcher)
        (sent,) = launcher.messages
        assert sent.failure is not None
        assert (sent.failure["kind"], sent.failure["message"]) == (kind, message)

    @pytest.mark.parametrize("what", ["narrower", "exit", "runtime", "value", "os"])
    def test_other_exceptions_are_not_reported(self, what: str) -> None:
        launcher = FakeLauncher()
        _invoke("act", what, launcher=launcher)
        assert launcher.messages == []

    def test_the_signature_is_kept(self) -> None:
        def command(one: int, *, two: str = "x") -> None: ...

        assert inspect.signature(reports_start_failure({})(command)) == inspect.signature(command)


@pytest.mark.parametrize("to_stderr", [False, True])
def test_printed_failure(to_stderr: bool, capsys: pytest.CaptureFixture[str]) -> None:
    failure = printed_failure(
        StartFailureKind.RUN_LIVE,
        "run [x] is live",
        file=sys.stderr if to_stderr else None,
        holder={"pid": 1},
    )
    captured = capsys.readouterr()
    printed, other = captured.out, captured.err
    if to_stderr:
        printed, other = other, printed
    assert (printed, other) == ("Error: run [x] is live\n", "")
    assert (failure.exit_code, failure.message, failure.holder) == (1, "run [x] is live", {"pid": 1})
