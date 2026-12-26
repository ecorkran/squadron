"""Every exit of a review command before its start has a kind (slice 484 D3).

Each case runs twice: as a plain command, whose exit code and text are pinned here, and
with a hook, which receives the kind.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator
from contextlib import AbstractContextManager, nullcontext
from dataclasses import dataclass, field
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
import typer
from click.testing import Result
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.cli.background.start_failure import StartFailure
from squadron.cli.background.start_hook import StartHook
from squadron.cli.commands import review
from squadron.cli.commands.review_start_checks import empty_scope_kind
from squadron.config.keys import REVIEW_PR_JUDGE_MODEL_KEY
from squadron.config.manager import set_config
from squadron.integrations.context_forge import (
    ContextForgeError,
    ContextForgeNotAvailable,
    ProjectInfo,
    SliceEntry,
    TaskEntry,
)
from squadron.models import aliases
from squadron.models.aliases import ModelAlias
from squadron.pipeline.start_failure_kind import StartFailureKind as Kind
from squadron.recipes.model_ref import RecipeRef
from squadron.recipes.recipe import Recipe
from squadron.recipes.recipe_search import PROJECT_RECIPES_DIR
from squadron.review.git_utils import EmptyScopeCase, EmptyScopeError
from tests.cli.background.fake_launcher import FakeLauncher
from tests.conftest import run_test_git

CF = "squadron.cli.commands.review.ContextForgeClient"
REVIEW_ID = "review-1"
KEY_VARIABLE = "OPENROUTER_API_KEY"
DESIGN = "project-documents/user/slices/118-slice.sample.md"
ARCH = "project-documents/user/architecture/100-arch.sample.md"

ALIASES: dict[str, ModelAlias] = {
    "keyed": {"profile": "openrouter", "model": "vendor/a"},
    "blind": {"profile": "openrouter", "model": "vendor/b", "tool_use": False},
    "claude": {"profile": "sdk", "model": "vendor/c"},
    "codex": {"profile": "openai-oauth", "model": "vendor/d"},
}
RECIPES = {
    "checked": "reviewers: [claude]\nverifiers: [keyed]\n",
    "pooled": "reviewers: [claude, keyed]\npool: true\n",
    "isolated": "reviewers: [codex]\nreviewer_options:\n  codex:\n    tools: false\n",
}


@dataclass
class Case:
    kind: Kind
    arguments: list[str]
    message: str
    code: int = 1
    #: What the command prints before the message: ``refuse()`` and two older checks print none.
    prefix: str = "Error: "
    on_stderr: bool = False
    #: A usage error, whose text Typer puts in a box.
    usage: bool = False
    during: Callable[[Path], AbstractContextManager[object]] = field(default=lambda _: nullcontext())


def _client(**answers: object) -> Callable[[Path], AbstractContextManager[object]]:
    """Context Forge with slice 118, or with the *answers* that differ."""

    def arrange(_: Path) -> AbstractContextManager[object]:
        client = MagicMock()
        client.list_slices.return_value = [
            SliceEntry(118, "Sample", DESIGN, "in_progress", False),
            SliceEntry(119, "Not designed", None, "not_started", False),
        ]
        client.list_tasks.return_value = [
            TaskEntry(index=118, files=[]),
            TaskEntry(index=119, files=["119-tasks.sample.md"]),
        ]
        client.get_project.return_value = ProjectInfo(ARCH, "100-slices.x", "Phase 6", "118", "sample")
        for name, error in answers.items():
            getattr(client, name).side_effect = error
        return patch(CF, return_value=client)

    return arrange


def _judge(alias: str) -> Callable[[Path], AbstractContextManager[object]]:
    def arrange(project: Path) -> AbstractContextManager[object]:
        set_config(REVIEW_PR_JUDGE_MODEL_KEY, alias, project=True, cwd=str(project))
        return nullcontext()

    return arrange


def _bad_rule(project: Path) -> AbstractContextManager[object]:
    rules = project / ".claude" / "rules"
    rules.mkdir(parents=True)
    (rules / "team.md").write_text("---\nsteps: [nosuchstep]\n---\n\nBe kind.\n")
    return nullcontext()


def _unreadable_scope(project: Path) -> AbstractContextManager[object]:
    error = EmptyScopeError("bad pattern", case=EmptyScopeCase.INVALID_EXCLUDE_PATTERN)
    return patch("squadron.cli.commands.review.assert_reviewable_scope", side_effect=error)


MISSING_AGAINST = "--against is required when not using a slice number."

CASES = {
    # A slice number
    "no context forge": Case(
        Kind.CF_MISSING,
        ["slice", "118"],
        "Context Forge (cf) is not installed or not on PATH.",
        during=_client(list_slices=ContextForgeNotAvailable("cf")),
    ),
    "context forge refuses": Case(
        Kind.CF_FAILED,
        ["code", "118"],
        "no project here",
        during=_client(list_slices=ContextForgeError("no project here")),
    ),
    "no such slice": Case(
        Kind.TARGET_NOT_FOUND,
        ["tasks", "999"],
        "No slice with index 999 in the current slice plan",
        during=_client(),
    ),
    "no design file": Case(
        Kind.TARGET_NOT_FOUND, ["slice", "119"], "No design file for slice 119.", during=_client()
    ),
    "no task file": Case(
        Kind.TARGET_NOT_FOUND, ["tasks", "118"], "No task file for slice 118.", during=_client()
    ),
    "tasks without a design": Case(
        Kind.TARGET_NOT_FOUND, ["tasks", "119"], "No design file for slice 119.", during=_client()
    ),
    "no diff range": Case(Kind.NOTHING_TO_REVIEW, ["code", "118"], "118", during=_client()),
    # A document
    "no such initiative": Case(Kind.TARGET_NOT_FOUND, ["arch", "999"], "999"),
    "no such document": Case(
        Kind.TARGET_NOT_FOUND,
        ["slice", "gone.md", "--against", "design.md"],
        "input file not found: gone.md",
    ),
    "no such parent": Case(
        Kind.TARGET_NOT_FOUND,
        ["tasks", "design.md", "--against", "gone.md"],
        "against file not found: gone.md",
    ),
    "a task file that is not text": Case(
        Kind.TARGET_NOT_FOUND,
        ["tasks", "binary.md", "--against", "design.md"],
        "Cannot read task file binary.md",
    ),
    "a slice design without its parent": Case(
        Kind.MISSING_PARAMETER, ["slice", "design.md"], MISSING_AGAINST
    ),
    "a task file without its parent": Case(
        Kind.MISSING_PARAMETER, ["tasks", "design.md"], MISSING_AGAINST
    ),
    # What a code review looks at
    "nothing given": Case(
        Kind.MISSING_PARAMETER, ["code"], "provide a slice number, --diff, --commit, or --files."
    ),
    "not a slice number": Case(
        Kind.INVALID_PARAMETER,
        ["code", "x12"],
        "slice number 'x12' is not numeric; provide a numeric slice, --diff, or --files.",
    ),
    "commit and diff": Case(
        Kind.INVALID_PARAMETER,
        ["code", "--diff", "HEAD~1", "--commit", "HEAD"],
        "--commit and --diff cannot be combined; pass one.",
    ),
    "unknown diff ref": Case(Kind.INVALID_PARAMETER, ["code", "--diff", "nosuch"], "nosuch", prefix=""),
    "unknown commit": Case(Kind.INVALID_PARAMETER, ["code", "--commit", "nosuch"], "nosuch", prefix=""),
    "unknown ref in a range": Case(
        Kind.INVALID_PARAMETER, ["code", "--diff", "nosuch..HEAD"], "nosuch..HEAD", prefix=""
    ),
    "a bad exclusion": Case(
        Kind.INVALID_PARAMETER, ["code", "--diff", "HEAD~1"], "bad pattern", during=_unreadable_scope
    ),
    "an empty range": Case(Kind.NOTHING_TO_REVIEW, ["code", "--diff", "HEAD"], "", prefix="Error:"),
    "only documents changed": Case(
        Kind.NOTHING_TO_REVIEW, ["code", "--diff", "HEAD~1"], "", prefix="Error:"
    ),
    # Rules
    "no such rules file": Case(
        Kind.INVALID_PARAMETER,
        ["code", "--files", "*.py", "--rules", "gone.md"],
        "Rules file not found: gone.md",
    ),
    "a bad project rule": Case(
        Kind.INVALID_PARAMETER, ["code", "--files", "*.py"], "nosuchstep", during=_bad_rule
    ),
    # The reviewer
    "unknown model": Case(
        Kind.CLASSIFICATION_FAILED, ["arch", "design.md", "--model", "nosuch"], "nosuch", prefix=""
    ),
    "a recipe that is refused": Case(
        Kind.CLASSIFICATION_FAILED,
        ["arch", "design.md", "--model", "pooled"],
        "recipe 'pooled': pool: true is refused in a review",
    ),
    "a reviewer that cannot be kept from tools": Case(
        Kind.CLASSIFICATION_FAILED,
        ["code", "--diff", "HEAD~2..HEAD~1", "--model", "isolated"],
        "reviewer_options.codex.tools: false",
        prefix="",
    ),
    "a verifier without its key": Case(
        Kind.MISSING_CREDENTIAL,
        ["code", "--diff", "HEAD~2..HEAD~1", "--model", "checked"],
        f"recipe 'checked': verifier 'keyed' needs {KEY_VARIABLE}, which is unset or empty",
    ),
    "an unknown param": Case(
        Kind.INVALID_PARAMETER,
        ["slice", "118", "-p", "x=1"],
        "Unknown --param key 'x' on a review command",
        code=2,
        usage=True,
    ),
    # A pull request
    "a dry run of nothing": Case(
        Kind.INVALID_PARAMETER, ["pr", "7", "--dry-run"], "--dry-run requires --post", prefix=""
    ),
    "inline without a post": Case(
        Kind.INVALID_PARAMETER, ["pr", "7", "--inline"], "--inline requires --post", prefix=""
    ),
    "a judge without a post": Case(
        Kind.INVALID_PARAMETER,
        ["pr", "7", "--judge"],
        "--judge requires --post",
        prefix="",
        on_stderr=True,
    ),
    "no judge set": Case(
        Kind.INVALID_PARAMETER,
        ["pr", "7", "--post", "--judge"],
        f"--judge needs a model: {REVIEW_PR_JUDGE_MODEL_KEY} is unset.",
        prefix="",
        on_stderr=True,
    ),
    "a judge without tools": Case(
        Kind.INVALID_PARAMETER,
        ["pr", "7", "--post", "--judge"],
        "judge 'blind' has tool_use = false",
        prefix="",
        on_stderr=True,
        during=_judge("blind"),
    ),
    "a judge without its key": Case(
        Kind.MISSING_CREDENTIAL,
        ["pr", "7", "--post", "--judge"],
        f"judge 'keyed' needs {KEY_VARIABLE}, which is unset or empty",
        prefix="",
        on_stderr=True,
        during=_judge("keyed"),
    ),
}


@pytest.fixture
def project(temp_git_repo: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A repository with code in its second commit and only a document in its last."""
    (temp_git_repo / "app.py").write_text("x = 1\n")
    recipes = temp_git_repo / PROJECT_RECIPES_DIR
    recipes.mkdir(parents=True)
    for name, body in RECIPES.items():
        (recipes / f"{name}.yaml").write_text(f"name: {name}\n{body}")
    run_test_git(temp_git_repo, "add", "-A")
    run_test_git(temp_git_repo, "commit", "-q", "-m", "code")
    (temp_git_repo / "design.md").write_text("# Design\n")
    (temp_git_repo / "binary.md").write_bytes(b"\xff\xfe\x00")
    run_test_git(temp_git_repo, "add", "-A")
    run_test_git(temp_git_repo, "commit", "-q", "-m", "documents")
    monkeypatch.chdir(temp_git_repo)
    monkeypatch.delenv(KEY_VARIABLE, raising=False)
    monkeypatch.setattr(aliases, "load_user_aliases", lambda: dict(ALIASES))
    # No case may get as far as a model: a wrong one would otherwise call the real service.
    ran = AsyncMock(side_effect=AssertionError("the review ran"))
    monkeypatch.setattr("squadron.cli.commands.review.run_review_with_profile", ran)
    monkeypatch.setattr(
        "squadron.cli.commands.review.run_recipe_cli", MagicMock(side_effect=ran.side_effect)
    )
    return temp_git_repo


@pytest.fixture(params=CASES.values(), ids=CASES.keys())
def case(request: pytest.FixtureRequest, project: Path) -> Iterator[Case]:
    chosen: Case = request.param
    with chosen.during(project):
        yield chosen


def _squash(text: str) -> str:
    """*text* without its line breaks, which depend on the width of the terminal."""
    return "".join(text.split())


def _invoke(case: Case, launcher: FakeLauncher | None = None) -> Result:
    hook = None if launcher is None else StartHook(launcher, REVIEW_ID, f"/records/{REVIEW_ID}.log")
    return CliRunner().invoke(app, ["review", *case.arguments], obj=hook)


def test_the_plain_command_prints_and_exits_as_before(case: Case) -> None:
    result = _invoke(case)

    assert result.exit_code == case.code, result.output
    assert isinstance(result.exception, SystemExit | None)
    printed, other = result.stdout, result.stderr
    if case.on_stderr or case.usage:
        printed, other = other, printed
    if case.usage:
        printed = printed.replace("│", "")
        assert "Usage: " in printed
    assert _squash(printed).startswith(_squash(case.prefix)) or case.usage
    assert _squash(case.message) in _squash(printed)
    assert "Error" not in other


def test_a_hook_gets_the_kind_and_the_same_text(case: Case) -> None:
    launcher = FakeLauncher()

    result = _invoke(case, launcher)

    assert result.exit_code == case.code, result.output
    (message,) = launcher.messages
    assert message.failure is not None
    assert message.failure["kind"] == case.kind
    text = str(message.failure["message"])
    assert text and _squash(case.message) in _squash(text)
    assert not text.startswith("Error")


@pytest.mark.parametrize("scope", list(EmptyScopeCase))
def test_every_empty_scope_has_a_kind(scope: EmptyScopeCase) -> None:
    empty = {EmptyScopeCase.NO_CHANGES, EmptyScopeCase.ALL_EXCLUDED}
    expected = Kind.NOTHING_TO_REVIEW if scope in empty else Kind.INVALID_PARAMETER
    error = EmptyScopeError("x", case=scope)
    assert empty_scope_kind(error) is expected
    fetched = Kind.GIT_FAILED if scope is EmptyScopeCase.UNCOMPUTABLE else expected
    assert empty_scope_kind(error, fetched=True) is fetched


def test_a_name_that_is_no_alias_and_has_no_profile(
    project: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """The recipe check finds it first, so no command gets here with one."""
    with pytest.raises(StartFailure) as raised:
        review._reject_unknown_alias("nosuch", None, None)  # pyright: ignore[reportPrivateUsage]

    assert raised.value.kind is Kind.CLASSIFICATION_FAILED
    assert capsys.readouterr().out.startswith("Error: ")


def test_a_recipe_where_none_can_run(project: Path, capsys: pytest.CaptureFixture[str]) -> None:
    ref = RecipeRef(MagicMock(spec=Recipe), project)
    ref.recipe.name = "checked"  # pyright: ignore[reportAttributeAccessIssue]

    with pytest.raises(typer.Exit) as raised:
        review._require_persist(None, ref)  # pyright: ignore[reportPrivateUsage]

    assert isinstance(raised.value, StartFailure)
    assert raised.value.kind is Kind.CLASSIFICATION_FAILED
    assert "recipe 'checked' is not supported here" in " ".join(capsys.readouterr().out.split())
