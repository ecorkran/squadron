"""The checks that only a background start makes (slice 482 D6, D8)."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest
from click.testing import Result
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.cli.background.start_failure import StartFailure
from squadron.cli.background.start_hook import StartHook
from squadron.cli.commands.run_background_checks import check_terminal_not_needed
from squadron.pipeline.executor import ExecutionStatus, PipelineResult, StepResult
from squadron.pipeline.pause_kind import CheckpointKind
from squadron.pipeline.start_failure_kind import StartFailureKind
from squadron.pipeline.state import StateManager
from squadron.recipes.recipe_search import PROJECT_RECIPES_DIR
from tests.cli.background.fake_launcher import FakeLauncher
from tests.pipeline.pause_support import over_limit_run, paused_run, write_definition

_RUN = "squadron.cli.commands.run"
RUN = "background-run"

_HEAD = "description: d\nparams: {}\nsteps:\n"
_ASK = "  - dispatch:\n      name: ask\n      model: MODEL\n      prompt: hello\n"
PIPELINES = {
    "openai": _HEAD + _ASK.replace("MODEL", "gpt54"),
    "claude": _HEAD + _ASK.replace("MODEL", "haiku"),
    "local": _HEAD + _ASK.replace("MODEL", "on-localhost"),
    "remote": _HEAD + _ASK.replace("MODEL", "elsewhere"),
    "no-profile": _HEAD + _ASK.replace("MODEL", "on-nothing"),
    "bad-auth": _HEAD + _ASK.replace("MODEL", "with-bad-auth"),
    "pool": "description: d\nparams:\n  model: pool:cheap\nsteps:\n"
    + _ASK.replace("MODEL", '"{model}"'),
    "loop": f"{_HEAD}  - loop:\n      name: rounds\n      max: 1\n      steps:\n"
    "        - dispatch:\n            model: gpt54\n            prompt: hello\n",
    "recipe": f"{_HEAD}  - review:\n      name: check\n      template: code\n      model: verified\n",
    "combed": f"{_HEAD}  - review:\n      name: check\n      template: code\n      model: combed\n",
    # Needs a key only for its first step.
    "two": _HEAD
    + _ASK.replace("MODEL", "gpt54")
    + _ASK.replace("MODEL", "haiku").replace("ask", "then"),
}
RECIPES = {
    "verified": "reviewers: [haiku-xhigh]\nverifiers: [sol-r]\n",
    "combed": "reviewers: [haiku-xhigh]\ncombs: [gpt54]\n",
}


def _write_home() -> None:
    config = Path.home() / ".config" / "squadron"
    config.mkdir(parents=True)
    (config / "providers.toml").write_text(
        '[profiles.here]\nprovider = "openai"\nbase_url = "http://127.0.0.1:9/v1"\n'
        '[profiles.there]\nprovider = "openai"\nbase_url = "http://models.example/v1"\n'
        'api_key_env = "THERE_KEY"\n'
        '[profiles.odd]\nprovider = "openai"\nauth_type = "guess"\n'
    )
    aliases = {
        "on-localhost": "here",
        "elsewhere": "there",
        "on-nothing": "nosuch",
        "with-bad-auth": "odd",
    }
    (config / "models.toml").write_text(
        "".join(f'[aliases.{a}]\nprofile = "{p}"\nmodel = "m-{a}"\n' for a, p in aliases.items())
    )
    (config / "pools.toml").write_text(
        '[pools.cheap]\ndescription = "d"\nmodels = ["elsewhere"]\nstrategy = "random"\n'
    )


@pytest.fixture
def executed(temp_git_repo: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[AsyncMock]:
    """A project with the pipelines, where nothing gets as far as a model."""
    _write_home()
    pipelines = temp_git_repo / "project-documents" / "user" / "pipelines"
    recipes = temp_git_repo / PROJECT_RECIPES_DIR
    for directory, files in ((pipelines, PIPELINES), (recipes, RECIPES)):
        directory.mkdir(parents=True)
        for name, text in files.items():
            head = f"name: {name}\n" if directory == recipes else ""
            (directory / f"{name}.yaml").write_text(head + text)
    monkeypatch.chdir(temp_git_repo)
    result = PipelineResult("x", ExecutionStatus.COMPLETED, [])
    with (
        patch(f"{_RUN}._check_cf"),
        patch("squadron.pipeline.run_session.open_pipeline_session", AsyncMock()),
        patch(f"{_RUN}.execute_pipeline", AsyncMock(return_value=result)) as execute,
    ):
        yield execute


def _start(*arguments: str) -> dict[str, object] | None:
    """Start with a hook; the failure it received, or ``None`` for a run that started."""
    launcher = FakeLauncher()
    hook = StartHook(launcher, RUN, "/runs/x.log")
    result = CliRunner().invoke(app, ["run", *arguments], obj=hook)
    failure = launcher.messages[-1].failure
    assert result.exit_code == (0 if failure is None else 1), result.output
    return failure


def _plain(*arguments: str) -> Result:
    return CliRunner().invoke(app, ["run", *arguments])


def _failed_run(pipeline: str, *, done: str | None = None) -> None:
    manager = StateManager()
    manager.init_run(pipeline, {}, run_id=RUN, working_directory=str(Path.cwd()))
    if done is not None:
        step = StepResult(done, "dispatch", ExecutionStatus.COMPLETED, action_results=[])
        manager.record_step_completed(RUN, step)
    manager.finalize(RUN, PipelineResult(pipeline, ExecutionStatus.FAILED, []))


@pytest.mark.parametrize(
    ("pipeline", "words"),
    [
        ("openai", ["step 'ask'", "profile 'openai'", "Set OPENAI_API_KEY environment variable"]),
        ("remote", ["step 'ask'", "profile 'there'", "Set THERE_KEY environment variable"]),
        ("loop", ["step 'rounds'", "profile 'openai'", "OPENAI_API_KEY"]),
        ("combed", ["step 'check'", "profile 'openai'", "OPENAI_API_KEY"]),
        ("recipe", ["recipe 'verified'", "verifier 'sol-r'", "OPENROUTER_API_KEY"]),
        ("no-profile", ["step 'ask'", "Profile 'nosuch' not found. Available profiles: ", "here"]),
        ("bad-auth", ["step 'ask'", "profile 'odd'", "Unknown auth_type 'guess'"]),
    ],
)
def test_a_missing_credential_refuses_the_start(
    executed: AsyncMock, pipeline: str, words: list[str]
) -> None:
    failure = _start(pipeline)
    assert failure is not None and failure["kind"] == StartFailureKind.MISSING_CREDENTIAL
    for word in words:
        assert word in str(failure["message"])
    assert not StateManager().has_record(RUN)
    executed.assert_not_awaited()


@pytest.mark.parametrize("pipeline", ["claude", "local", "pool"])
def test_a_run_that_needs_no_key_starts(executed: AsyncMock, pipeline: str) -> None:
    assert _start(pipeline) is None
    executed.assert_awaited_once()


def test_a_key_starts_the_run(executed: AsyncMock, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OPENAI_API_KEY", "key")
    assert _start("openai") is None
    executed.assert_awaited_once()


def test_a_key_for_a_step_that_is_done_is_not_needed(executed: AsyncMock) -> None:
    _failed_run("two", done="ask")
    assert _start("--resume", RUN) is None
    executed.assert_awaited_once()


def test_a_key_for_a_step_before_from_is_not_needed(executed: AsyncMock) -> None:
    assert _start("two", "--from", "then") is None
    executed.assert_awaited_once()


def test_a_key_for_the_step_to_resume_is_needed(executed: AsyncMock) -> None:
    _failed_run("two")
    failure = _start("--resume", RUN)
    assert failure is not None and failure["kind"] == StartFailureKind.MISSING_CREDENTIAL
    executed.assert_not_awaited()


def test_from_an_unknown_step(executed: AsyncMock) -> None:
    failure = _start("two", "--from", "nosuch")
    assert failure is not None and failure["kind"] == StartFailureKind.INVALID_PARAMETER
    assert "'nosuch'" in str(failure["message"]) and "ask, then" in str(failure["message"])
    executed.assert_not_awaited()


@pytest.mark.parametrize("arguments", [["openai"], ["no-profile"], ["two", "--from", "nosuch"]])
def test_a_plain_run_is_not_checked(executed: AsyncMock, arguments: list[str]) -> None:
    assert _plain(*arguments).exit_code == 0
    executed.assert_awaited_once()


# -- a pause that needs a terminal --------------------------------------------------------


def _paused_step(manager: StateManager, run_id: str) -> str:
    checkpoint = manager.load(run_id).checkpoint
    assert checkpoint is not None
    return checkpoint.step


@pytest.mark.parametrize("kind", list(CheckpointKind))
def test_only_an_interactive_checkpoint_needs_a_terminal(
    kind: CheckpointKind, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    manager = StateManager()
    run_id, _ = paused_run(manager, kind)
    state, step = manager.load(run_id), _paused_step(manager, run_id)
    if kind is not CheckpointKind.INTERACTIVE_CHECKPOINT:
        check_terminal_not_needed(state, step)
        return
    with pytest.raises(StartFailure) as raised:
        check_terminal_not_needed(state, step)
    assert raised.value.kind is StartFailureKind.NEEDS_TERMINAL
    assert f"sq run --resume {run_id}" in raised.value.message


def test_a_pause_without_any_option_is_not_refused_here(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    manager = StateManager()
    run_id, _ = over_limit_run(manager)
    check_terminal_not_needed(manager.load(run_id), _paused_step(manager, run_id))


@pytest.mark.parametrize("hooked", [True, False])
def test_a_resume_at_an_interactive_checkpoint(executed: AsyncMock, hooked: bool) -> None:
    manager = StateManager()
    run_id, definition = paused_run(manager, CheckpointKind.INTERACTIVE_CHECKPOINT)
    write_definition(Path.cwd(), definition)
    path = manager.runs_dir / f"{run_id}.json"
    before = path.read_bytes()
    if not hooked:
        _plain("--resume", run_id)
        executed.assert_awaited_once()
        return
    failure = _start("--resume", run_id)
    assert failure is not None and failure["kind"] == StartFailureKind.NEEDS_TERMINAL
    assert path.read_bytes() == before
    executed.assert_not_awaited()
