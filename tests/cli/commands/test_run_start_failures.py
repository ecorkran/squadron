"""Every exit of ``sq run`` before the start has a kind (slice 482 D4).

One case for each row of the design's second table. Each runs twice: as a plain command,
whose exit code and text are pinned here, and with a hook, which receives the kind.
"""

from __future__ import annotations

import json
import os
import shutil
from collections.abc import Callable, Iterator
from contextlib import AbstractContextManager, nullcontext
from dataclasses import dataclass, field
from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest
from click.testing import Result
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.cli.background.start_hook import StartHook
from squadron.integrations.context_forge import ContextForgeError, ContextForgeNotAvailable
from squadron.pipeline.control_params import RUN_UNTIL
from squadron.pipeline.executor import ExecutionStatus, StepResult
from squadron.pipeline.owned_record import RunOwner
from squadron.pipeline.run_claim import claim_lock
from squadron.pipeline.run_lock import project_run_lock
from squadron.pipeline.start_failure_kind import StartFailureKind as Kind
from squadron.pipeline.state import StateManager
from tests.cli.background.failure_cases import REVIEW_KINDS
from tests.cli.background.fake_launcher import FakeLauncher

CF = "squadron.cli.commands.run.ContextForgeClient.get_project"
RUN = "taken"
MISSING_DIRECTORY = "/nowhere/at/all"

DISPATCH = "steps:\n  - dispatch:\n      name: ask\n      model: gpt54\n      prompt: hello\n"
PIPELINES = {
    "talk": f"description: d\nparams: {{}}\n{DISPATCH}",
    "word": f"description: d\nparams:\n  word: required\n{DISPATCH}",
    "alias": "description: d\nparams:\n  model: gpt54\nsteps:\n"
    '  - dispatch:\n      model: "{model}"\n      prompt: hello\n',
    "commits": "description: d\nparams: {}\nsteps:\n  - commit:\n      message: m\n      paths: [a]\n",
    "locked": "description: d\nparams: {}\nsteps:\n  - branch: enter\n",
    "broken": "description: [\n",
    "badly-shaped": "description: d\nsteps: 7\n",
    "not-valid": "description: d\nparams: {}\nsteps:\n  - nosuchstep: {}\n",
}


@dataclass
class Case:
    kind: Kind
    arguments: list[str]
    code: int
    message: str
    on_stderr: bool = False
    #: Changes the project before the command, and is undone after it.
    during: Callable[[Path], AbstractContextManager[object]] = field(default=lambda _: nullcontext())
    holder_run: str | None = None
    has_holder: bool = False
    #: A usage error, whose text Typer puts in a box.
    usage: bool = False
    #: The command ends with this exception, a traceback for a user, instead of an exit.
    raises: str | None = None


def _run_of(
    pipeline: str, *, done: bool = False, directory: str | None = None, params: object = None
) -> Callable[[Path], AbstractContextManager[object]]:
    """The run ``RUN`` of *pipeline*, failed before its first step or with it *done*."""

    def make(project: Path) -> AbstractContextManager[object]:
        manager = StateManager()
        recorded = directory or str(project)
        values = dict(params) if isinstance(params, dict) else {}
        path = project / "project-documents" / "user" / "pipelines" / f"{pipeline}.yaml"
        manager.init_run(
            pipeline, values, run_id=RUN, working_directory=recorded, pipeline_path=str(path)
        )
        if done:
            step = StepResult("ask", "dispatch", ExecutionStatus.COMPLETED, action_results=[])
            manager.record_step_completed(RUN, step)
        return nullcontext()

    return make


def _live(project: Path) -> AbstractContextManager[object]:
    StateManager().init_run(
        "talk", {}, run_id=RUN, owner=RunOwner.current(30), working_directory=str(project)
    )
    return nullcontext()


def _claimed(project: Path) -> AbstractContextManager[object]:
    _run_of("talk")(project)
    return claim_lock(StateManager().runs_dir, RUN)


def _locked_by_a_run(project: Path) -> AbstractContextManager[object]:
    StateManager().init_run("locked", {}, run_id=RUN, owner=RunOwner.current(30))
    return project_run_lock(str(project))


def _unreadable(project: Path) -> AbstractContextManager[object]:
    _run_of("talk")(project)
    path = StateManager().runs_dir / f"{RUN}.json"
    path.write_text(json.dumps({**json.loads(path.read_text()), "schema_version": 99}))
    return nullcontext()


def _no_git(_: Path) -> AbstractContextManager[object]:
    return patch.dict(os.environ, {"PATH": "/nowhere"})


def _no_repository(project: Path) -> AbstractContextManager[object]:
    shutil.rmtree(project / ".git")
    return nullcontext()


def _cf(error: Exception) -> Callable[[Path], AbstractContextManager[object]]:
    return lambda _: patch(CF, side_effect=error)


CASES = {
    "unknown pipeline": Case(
        Kind.UNKNOWN_PIPELINE, ["nosuch"], 1, "Error: Pipeline 'nosuch' not found."
    ),
    "unknown pipeline of a run": Case(
        Kind.UNKNOWN_PIPELINE,
        ["--resume", RUN],
        1,
        "Error: Pipeline '{pipelines}/gone.yaml' not found.",
        on_stderr=True,
        during=_run_of("gone"),
    ),
    "not yaml": Case(
        Kind.INVALID_PIPELINE, ["broken"], 1, "while parsing a flow node", raises="ParserError"
    ),
    "not a pipeline": Case(
        Kind.INVALID_PIPELINE,
        ["badly-shaped"],
        1,
        "validation error for PipelineSchema",
        raises="ValidationError",
    ),
    "a run's pipeline is not yaml": Case(
        Kind.INVALID_PIPELINE,
        ["--resume", RUN],
        1,
        "Error: Pipeline '{pipelines}/broken.yaml' failed to load: while parsing a flow node",
        on_stderr=True,
        during=_run_of("broken"),
    ),
    "a run's pipeline changed shape": Case(
        Kind.INVALID_PIPELINE,
        ["--resume", RUN],
        1,
        "Error: the pipeline changed shape since the run started: ",
        on_stderr=True,
        during=_run_of("talk", params={RUN_UNTIL: "gone"}),
    ),
    "not valid": Case(
        Kind.INVALID_PIPELINE,
        ["not-valid"],
        1,
        "Error: Pipeline 'not-valid' has validation errors: ",
        on_stderr=True,
    ),
    "a run's pipeline is not valid": Case(
        Kind.INVALID_PIPELINE,
        ["--resume", RUN],
        1,
        "Pipeline '{pipelines}/not-valid.yaml' has validation errors: ",
        during=_run_of("not-valid"),
        raises="ValueError",
    ),
    "no target": Case(
        Kind.MISSING_PARAMETER,
        ["word"],
        2,
        "Pipeline 'word' requires a 'word' argument.",
        usage=True,
    ),
    "a param without a value": Case(
        Kind.INVALID_PARAMETER,
        ["talk", "--param", "x"],
        2,
        "Invalid --param 'x' in 'x': expected key=value",
        usage=True,
    ),
    "until an unknown step": Case(
        Kind.INVALID_PARAMETER, ["talk", "--until", "nosuch"], 2, "nosuch", usage=True
    ),
    "until and producer-only": Case(
        Kind.INVALID_PARAMETER,
        ["talk", "--until", "ask", "--producer-only"],
        2,
        "--until cannot be combined with --producer-only.",
        usage=True,
    ),
    "a decision without a resume": Case(
        Kind.INVALID_PARAMETER,
        ["talk", "--decision", "accept"],
        2,
        "Error: --decision and --instructions require --resume <run_id>.",
        on_stderr=True,
    ),
    "accept at a step that is no loop": Case(
        Kind.INVALID_PARAMETER,
        ["--resume", RUN, "--decision", "accept"],
        2,
        "Error: --decision accept needs a run paused at a loop step; 'ask' is a dispatch step.",
        on_stderr=True,
        during=_run_of("talk"),
    ),
    "producer-only without a producer": Case(
        Kind.INVALID_PARAMETER, ["talk", "--producer-only"], 1, "Error: ", on_stderr=True
    ),
    "producer-only and from": Case(
        Kind.INVALID_PARAMETER,
        ["talk", "--producer-only", "--from", "ask"],
        1,
        "Error: --producer-only cannot be combined with --from.",
        on_stderr=True,
    ),
    "resume and from": Case(
        Kind.INVALID_PARAMETER,
        ["--resume", RUN, "--from", "ask"],
        1,
        "Error: --resume and --from cannot be used together.",
    ),
    "resume and run-id": Case(
        Kind.INVALID_PARAMETER,
        ["--resume", RUN, "--run-id", "x"],
        1,
        "Error: --resume and --run-id cannot be used together.",
    ),
    "a verdict without step-done": Case(
        Kind.INVALID_PARAMETER,
        ["talk", "--verdict", "PASS"],
        1,
        "Error: --verdict requires --step-done.",
    ),
    "directory gone": Case(
        Kind.DIRECTORY_MISSING,
        ["--resume", RUN],
        1,
        f"Error: run {RUN} started in {MISSING_DIRECTORY}, which no longer exists.",
        during=_run_of("talk", directory=MISSING_DIRECTORY),
    ),
    "live": Case(
        Kind.RUN_LIVE,
        ["--resume", RUN],
        1,
        f"Error: Run '{RUN}' is still running under pid ",
        during=_live,
        has_holder=True,
        holder_run=RUN,
    ),
    "claimed by another resume": Case(
        Kind.RUN_LIVE,
        ["--resume", RUN],
        1,
        "another resume is claiming a run",
        during=_claimed,
    ),
    "nothing left": Case(
        Kind.NOTHING_TO_RESUME,
        ["--resume", RUN],
        0,
        "All steps already completed. Nothing to resume.",
        during=_run_of("talk", done=True),
    ),
    "unknown alias": Case(
        Kind.CLASSIFICATION_FAILED,
        ["alias", "--model", "nosuch"],
        1,
        "Error: Pipeline classification failed — ",
    ),
    "locked": Case(
        Kind.CHECKOUT_LOCKED,
        ["locked"],
        2,
        "Error: another squadron run holds the project lock ({project}/.git/squadron-run.flock); "
        "one mutating run per project at a time",
        during=_locked_by_a_run,
        has_holder=True,
        holder_run=RUN,
    ),
    "locked by no run": Case(
        Kind.CHECKOUT_LOCKED,
        ["locked"],
        2,
        "Error: another squadron run holds the project lock ({project}/.git/squadron-run.flock); "
        "one mutating run per project at a time",
        during=lambda project: project_run_lock(str(project)),
        has_holder=True,
    ),
    "no git": Case(
        Kind.GIT_MISSING,
        ["locked"],
        2,
        "Error: cannot find the git dir for the project run lock: ",
        during=_no_git,
    ),
    "no repository": Case(
        Kind.GIT_FAILED,
        ["locked"],
        2,
        "Error: cannot find the git dir for the project run lock: fatal: not a git repository",
        during=_no_repository,
    ),
    "no cf": Case(
        Kind.CF_MISSING,
        ["commits"],
        1,
        "Error: Context Forge (cf) is not installed or not on PATH. "
        "Install it with: npm install -g @context-forge/cli",
        during=_cf(ContextForgeNotAvailable("no cf")),
    ),
    "cf refuses": Case(
        Kind.CF_FAILED,
        ["commits"],
        1,
        "Error: Context Forge pre-flight check failed — no project here",
        during=_cf(ContextForgeError("no project here")),
    ),
    "id taken": Case(
        Kind.RUN_EXISTS,
        ["talk", "--run-id", RUN],
        1,
        f"Error: run state for '{RUN}' already exists",
        on_stderr=True,
        during=_run_of("talk"),
    ),
    "id not valid": Case(
        Kind.INVALID_RUN_ID,
        ["talk", "--run-id", "../x"],
        1,
        "Error: invalid run id '../x'",
        on_stderr=True,
    ),
    "no such run": Case(
        Kind.RUN_NOT_FOUND, ["--resume", "nosuch"], 1, "Error: Run 'nosuch' not found."
    ),
    "record from a later version": Case(
        Kind.RUN_UNREADABLE, ["--resume", RUN], 1, "Error: ", during=_unreadable
    ),
}


@pytest.fixture(params=CASES.values(), ids=CASES.keys())
def case(
    request: pytest.FixtureRequest, temp_git_repo: Path, monkeypatch: pytest.MonkeyPatch
) -> Iterator[Case]:
    """A project with every pipeline, in the state the case needs."""
    pipelines = temp_git_repo / "project-documents" / "user" / "pipelines"
    pipelines.mkdir(parents=True)
    for name, text in PIPELINES.items():
        (pipelines / f"{name}.yaml").write_text(text)
    monkeypatch.chdir(temp_git_repo)
    # With a hook the credentials are checked before some of the cases.
    monkeypatch.setenv("OPENAI_API_KEY", "not-a-key")
    # No case may get as far as a model: a wrong one would otherwise call the real service.
    monkeypatch.setattr(
        "squadron.cli.commands.run.execute_pipeline",
        AsyncMock(side_effect=AssertionError("the pipeline ran")),
    )
    chosen: Case = request.param
    chosen_text = chosen.message.replace("{pipelines}", str(pipelines))
    with chosen.during(temp_git_repo):
        yield Case(**{**vars(chosen), "message": chosen_text.replace("{project}", str(temp_git_repo))})


def _squash(text: str) -> str:
    """*text* without its line breaks, which depend on how long the temporary paths are."""
    return "".join(text.split())


def _invoke(case: Case, launcher: FakeLauncher | None = None) -> Result:
    hook = None if launcher is None else StartHook(launcher, RUN, f"/runs/{RUN}.log")
    return CliRunner().invoke(app, ["run", *case.arguments], obj=hook)


def test_the_plain_command_prints_and_exits_as_before(case: Case) -> None:
    result = _invoke(case)
    assert result.exit_code == case.code, result.output
    if case.raises is not None:
        assert case.raises in [cls.__name__ for cls in type(result.exception).__mro__]
        assert _squash(case.message) in _squash(str(result.exception))
        assert "Error" not in result.output
        return
    assert isinstance(result.exception, SystemExit | None)
    printed, other = result.stdout, result.stderr
    if case.on_stderr or case.usage:
        printed, other = other, printed
    if case.usage:
        printed = printed.replace("│", "")
        assert "Usage: " in printed and _squash(case.message) in _squash(printed)
    else:
        assert _squash(printed).startswith(_squash(case.message)) or case.during is _claimed
        assert _squash(case.message) in _squash(printed)
    assert "Error" not in other and "completed" not in other


def test_a_hook_gets_the_kind_and_the_same_text(case: Case) -> None:
    launcher = FakeLauncher()
    result = _invoke(case, launcher)
    assert result.exit_code == case.code, result.output
    (failure,) = [message.failure for message in launcher.messages if message.failure is not None]
    assert failure["kind"] == case.kind
    assert _squash(case.message.removeprefix("Error: ")) in _squash(str(failure["message"]))
    holder = {"pid": os.getpid(), "run_id": case.holder_run} if case.has_holder else None
    assert failure["holder"] == holder
    assert failure["paused_run"] is None


def test_the_table_has_every_kind_of_this_task() -> None:
    later = {
        Kind.UNSUPPORTED_PLATFORM,
        Kind.PROMPT_ONLY_RUN,
        Kind.NEEDS_TERMINAL,
        Kind.DIRECTORY_UNKNOWN,
        Kind.MISSING_CREDENTIAL,
        Kind.PAUSED_RUN_EXISTS,
        Kind.LOG_FAILED,
        Kind.START_TIMEOUT,
        Kind.START_UNCONFIRMED,
        Kind.START_FAILED,
    }
    assert {case.kind for case in CASES.values()} | later == set(Kind) - REVIEW_KINDS
