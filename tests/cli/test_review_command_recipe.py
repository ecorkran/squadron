"""``sq review code`` with a recipe whose reviewer runs ``/code-review`` (slice 957)."""

from __future__ import annotations

from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock, patch

import pytest
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.cli.commands import review_recipe as cli_review_recipe
from squadron.config.manager import set_config
from squadron.metrology.project_id import ProjectId, ProjectIdSource
from squadron.recipes import recipe_review
from squadron.recipes.recipe_search import PROJECT_RECIPES_DIR
from squadron.review import persistence
from squadron.review.models import Verdict
from squadron.review.persistence import SliceInfo
from tests.providers.sdk.command_streams import CommandStream, command_stream, recorded_version
from tests.providers.sdk.scripted_client import ScriptedClient
from tests.recipes.support import FakeRecipeSink, review_result
from tests.review.command_review.support import (
    CITED_FILE,
    FILE_LINES,
    RAN_LINE,
    RANGE,
    RECIPE,
    REVIEWER,
    answered,
    commit_files,
    commit_one_line_change,
    finding,
    write_python_rule,
)

SLICE = SliceInfo(
    index=957,
    name="fixture",
    slice_name="fixture",
    design_file="project-documents/user/slices/957-slice.fixture.md",
    task_files=[],
    arch_file="project-documents/user/architecture/900-arch.fixture.md",
    project="fixture",
)
PROJECT = ProjectId(value="github.com/x/fixture", source=ProjectIdSource.REMOTE)


@pytest.fixture
def repo(changed_repo: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setattr(recipe_review, "derive_project_id", lambda cwd: PROJECT)
    return changed_repo


@pytest.fixture
def sink(monkeypatch: pytest.MonkeyPatch) -> FakeRecipeSink:
    fake = FakeRecipeSink()
    monkeypatch.setattr(cli_review_recipe, "metrology_recipe_sink", lambda cwd: fake)
    return fake


def _code(repo: Path, *args: str, model: str | None = RECIPE) -> Any:
    named = [] if model is None else ["--model", model]
    argv = ["review", "code", "957", "--diff", RANGE, "--cwd", str(repo), *named, *args]
    with patch("squadron.cli.commands.review._resolve_slice_number", return_value=SLICE):
        return CliRunner().invoke(app, argv)


def _review_text() -> str:
    """The one review file saved: the suite sends them to ``cli-reviews`` beside the repo."""
    (saved,) = Path(persistence.REVIEWS_DIR).glob("*.md")
    return saved.read_text(encoding="utf-8")


# --- The caller's own rules (D2) ----------------------------------------------------------


@pytest.mark.parametrize("source", ["--rules", "--rules-dir", "default_rules"])
def test_the_callers_rules_are_refused_with_no_call(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, source: str
) -> None:
    client = ScriptedClient().install(monkeypatch)
    rules = write_python_rule(tmp_path / "own-rules")
    args: list[str] = []
    if source == "default_rules":
        set_config(source, str(rules / "python.md"))
    else:
        args = [source, str(rules if source == "--rules-dir" else rules / "python.md")]

    refused = _code(repo, *args)

    assert refused.exit_code == 1
    assert f"recipe '{RECIPE}'" in refused.output and "would not get the rules" in refused.output
    assert client.options == []

    ScriptedClient(answered(findings=[])).install(monkeypatch)
    suppressed = _code(repo, *args, "--no-rules")
    assert suppressed.exit_code == 0, suppressed.output


@pytest.mark.parametrize("by_config", [False, True], ids=["project rules", "rules_dir key"])
def test_rules_squadron_finds_are_no_refusal(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, sink: FakeRecipeSink, by_config: bool
) -> None:
    client = ScriptedClient(answered(findings=[])).install(monkeypatch)
    if by_config:
        set_config("rules_dir", str(write_python_rule(tmp_path / "shared-rules")))
    else:
        write_python_rule(repo / ".claude" / "rules")

    result = _code(repo)

    assert result.exit_code == 0, result.output
    assert len(client.queries) == 1 and "tabs" not in client.queries[0]


def test_rules_with_no_model_named_reach_squadrons_reviewer(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, sink: FakeRecipeSink
) -> None:
    review = AsyncMock(return_value=review_result([]))
    monkeypatch.setattr(recipe_review, "run_review_with_profile", review)

    result = _code(repo, "--rules", str(write_python_rule(tmp_path / "own") / "python.md"), model=None)

    assert result.exit_code == 0, result.output
    assert "Use tabs everywhere." in review.call_args.kwargs["rules_content"]


# --- The review file and the record (D6, D8) ----------------------------------------------


def test_the_review_file_and_the_record_say_what_ran(
    repo: Path, monkeypatch: pytest.MonkeyPatch, sink: FakeRecipeSink
) -> None:
    ScriptedClient(command_stream(CommandStream.GOOD)).install(monkeypatch)

    result = _code(repo)

    assert result.exit_code == 0, result.output
    text = _review_text()
    assert f"{RAN_LINE}{recorded_version()})." in text.splitlines()
    assert f"aiModel: {RECIPE}" in text and f"verdict: {Verdict.CONCERNS.value}" in text
    assert f"{CITED_FILE}:5" in text
    ((record, _raw),) = sink.writes
    assert [config.command for config in record.planned] == ["code-review"]
    assert record.verdict is Verdict.CONCERNS


def test_the_review_file_claims_no_rules_the_command_did_not_get(
    repo: Path, monkeypatch: pytest.MonkeyPatch, sink: FakeRecipeSink
) -> None:
    write_python_rule(repo / ".claude" / "rules")
    ScriptedClient(answered(findings=[])).install(monkeypatch)

    _code(repo)

    lines = _review_text().splitlines()
    assert "projectRules: []" in lines and "rulesSource: none" in lines


def test_a_recipe_that_also_has_an_ordinary_reviewer_names_its_rules(
    repo: Path, monkeypatch: pytest.MonkeyPatch, sink: FakeRecipeSink
) -> None:
    write_python_rule(repo / ".claude" / "rules")
    recipes = repo / PROJECT_RECIPES_DIR
    recipes.mkdir(parents=True)
    (recipes / "both.yaml").write_text(
        f"name: both\nreviewers: [{REVIEWER}, haiku]\n"
        f"reviewer_options:\n  {REVIEWER}: {{command: code-review}}\n"
    )
    monkeypatch.setattr(
        recipe_review, "run_review_with_profile", AsyncMock(return_value=review_result([]))
    )
    ScriptedClient(answered(findings=[])).install(monkeypatch)

    _code(repo, model="both")

    lines = _review_text().splitlines()
    assert "projectRules: [python.md]" in lines and "rulesSource: project" in lines


def test_a_failed_login_is_unknown_and_exits_1(
    repo: Path, monkeypatch: pytest.MonkeyPatch, sink: FakeRecipeSink
) -> None:
    refused = command_stream(CommandStream.LOGIN_FAILURE)
    ScriptedClient(refused, refused).install(monkeypatch)

    result = _code(repo)

    assert result.exit_code == 1
    assert Verdict.UNKNOWN.value in result.output
    assert "Please run /login" in " ".join(result.output.split())
    assert f"verdict: {Verdict.UNKNOWN.value}" in _review_text()


# --- What is refused, and the loop --------------------------------------------------------


@pytest.mark.parametrize("changed", ["notes.md", "config.yaml"])
def test_a_diff_with_no_code_is_refused_with_no_call(
    repo: Path, monkeypatch: pytest.MonkeyPatch, changed: str
) -> None:
    commit_files(repo, changed)
    client = ScriptedClient().install(monkeypatch)

    result = _code(repo)

    assert result.exit_code == 1 and "Error" in result.output
    assert client.options == []


def test_a_document_review_is_refused_with_no_call(repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    client = ScriptedClient().install(monkeypatch)
    for document in (SLICE["design_file"], SLICE["arch_file"]):
        assert document is not None
        (repo / document).parent.mkdir(parents=True, exist_ok=True)
        (repo / document).write_text("# document\n")
    monkeypatch.chdir(repo)

    with patch("squadron.cli.commands.review._resolve_slice_number", return_value=SLICE):
        result = CliRunner().invoke(
            app, ["review", "slice", "957", "--cwd", str(repo), "--model", RECIPE, "--no-save"]
        )

    assert result.exit_code == 1
    assert f"recipe '{RECIPE}'" in result.output and "template 'slice'" in result.output
    assert client.options == []


def test_max_builds_the_loop_with_the_recipe() -> None:
    with (
        patch("squadron.cli.commands.review.run_review_revise", return_value=0) as run,
        patch("squadron.cli.commands.review_revise._require_branch_preconditions"),
    ):
        result = CliRunner().invoke(app, ["review", "code", "957", "--max", "1", "--model", RECIPE])

    assert result.exit_code == 0, result.output
    assert (run.call_args.args[2], run.call_args.args[4]) == (RECIPE, 1)


# --- What gates (D3, 954) -----------------------------------------------------------------


@pytest.mark.parametrize(
    ("fields", "gates"),
    [
        ({"severity": "pre_existing", "line": 5}, True),
        ({"severity": "pre_existing", "line": FILE_LINES}, False),
        ({"severity": "important", "line": FILE_LINES}, False),
        ({"severity": "important", "line": None}, True),
    ],
    ids=["old bug on a changed line", "old bug far away", "important far away", "no line"],
)
def test_the_lines_of_the_change_decide_what_gates(
    repo: Path,
    monkeypatch: pytest.MonkeyPatch,
    sink: FakeRecipeSink,
    fields: dict[str, object],
    gates: bool,
) -> None:
    commit_one_line_change(repo)
    ScriptedClient(answered(findings=[finding(**fields)])).install(monkeypatch)

    result = _code(repo)

    assert result.exit_code == 0, result.output
    text = _review_text()
    assert ("## Outside the change" in text) is not gates
    expected = Verdict.CONCERNS if gates else Verdict.PASS
    assert f"verdict: {expected.value}" in text
