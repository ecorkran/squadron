"""``sq review`` with a recipe name: refusals, dispatch, output and exit codes (slice 434)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.cli.commands import review_recipe as cli_review_recipe
from squadron.core.finding_categories import ReviewCategory
from squadron.metrology.errors import MetrologyStoreError
from squadron.metrology.project_id import ProjectId, ProjectIdSource
from squadron.metrology.review_ingest import IngestResult, ingest_reviews
from squadron.metrology.store import MetrologyStore
from squadron.models import aliases
from squadron.project_rules.render import RULES_SEPARATOR
from squadron.providers.base import ProviderCapabilities
from squadron.recipes import recipe_review
from squadron.recipes.recipe_merge import NOT_GATING_HEADING
from squadron.recipes.recipe_search import PROJECT_RECIPES_DIR, shipped_recipes_dir
from squadron.review.default_reviewer import CODE_REVIEW_MODEL, CODE_REVIEW_RECIPE
from squadron.review.models import Severity, Verdict
from squadron.review.persistence import SliceInfo
from squadron.review.templates import BuiltinReviewTemplate
from tests.pipeline.actions.line_pass_support import (
    CONFIRMED,
    DISPUTED,
    LINE_PASS_VERIFIED,
    verified_script,
)
from tests.recipes.conftest import RECIPE_ALIASES
from tests.recipes.support import (
    RECIPE_NAME,
    RECIPE_TEXT,
    FakeRecipeSink,
    Scripted,
    ScriptedReviewCall,
    decisions_text,
    defect_repo,
    provider_error,
    review_finding,
    review_result,
)

CLI_REVIEWS = "cli-reviews"
PROJECT = ProjectId(value="github.com/x/fixture", source=ProjectIdSource.REMOTE)
SLICE = SliceInfo(
    index=100,
    name="fixture",
    slice_name="fixture",
    design_file="project-documents/user/slices/100-slice.fixture.md",
    task_files=[],
    arch_file="",
    project="fixture",
)
A1 = review_finding("a1")
B_FAIL = review_finding("b-fail", Severity.FAIL)


def comb(*pairs: tuple[str, str]) -> Scripted:
    return review_result([], Verdict.PASS, raw=decisions_text(*pairs))


def _script(**overrides: list[Scripted]) -> dict[str, list[Scripted]]:
    script: dict[str, list[Scripted]] = {
        "rev-a": [review_result([A1])],
        "rev-b": [review_result([B_FAIL], Verdict.FAIL)],
        "comb-1": [comb(("F1", "KEEP"))],
        "comb-2": [comb(("F1", "KEEP"))],
    }
    script.update(overrides)
    return script


def _write_recipe(repo: Path, name: str, body: str) -> None:
    (repo / PROJECT_RECIPES_DIR / f"{name}.yaml").write_text(f"name: {name}\n{body}", encoding="utf-8")


@pytest.fixture
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, patch_config_paths: dict[str, Path]) -> Path:
    monkeypatch.setattr(aliases, "load_user_aliases", lambda: dict(RECIPE_ALIASES))
    root = defect_repo(tmp_path / "repo")
    (root / PROJECT_RECIPES_DIR).mkdir(parents=True)
    (root / PROJECT_RECIPES_DIR / f"{RECIPE_NAME}.yaml").write_text(RECIPE_TEXT, encoding="utf-8")
    monkeypatch.setattr(recipe_review, "derive_project_id", lambda cwd: PROJECT)
    return root


@pytest.fixture
def sink(monkeypatch: pytest.MonkeyPatch) -> FakeRecipeSink:
    fake = FakeRecipeSink()
    monkeypatch.setattr(cli_review_recipe, "metrology_recipe_sink", lambda cwd: fake)
    return fake


def _scripted(monkeypatch: pytest.MonkeyPatch, **overrides: list[Scripted]) -> ScriptedReviewCall:
    scripted = ScriptedReviewCall(_script(**overrides))
    monkeypatch.setattr(recipe_review, "run_review_with_profile", scripted)
    return scripted


def _code(repo: Path, *args: str, slice_number: str | None = "100") -> Any:
    argv = ["review", "code"]
    if slice_number is not None:
        argv.append(slice_number)
    argv += ["--cwd", str(repo), *args]
    with patch("squadron.cli.commands.review._resolve_slice_number", return_value=SLICE):
        return CliRunner().invoke(app, argv)


def _review_files(repo: Path) -> list[Path]:
    """The suite's autouse fixture sends CLI review saves to ``<tmp>/cli-reviews``."""
    return sorted((repo.parent / CLI_REVIEWS).glob("*.md"))


# --- Task 18: classification, refusals, dispatch ------------------------------------------


def test_unknown_name_exits_1_with_no_call(repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    scripted = _scripted(monkeypatch)
    result = _code(repo, "--diff", "HEAD~1", "--model", "no-such-name", "--no-save")
    assert result.exit_code == 1
    assert "no-such-name" in result.output and "Known recipes" in result.output
    assert scripted.calls == []


def test_collision_exits_1_with_no_call(repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _write_recipe(repo, "rev-a", "reviewers: [rev-b]\n")
    scripted = _scripted(monkeypatch)
    result = _code(repo, "--diff", "HEAD~1", "--model", "rev-a", "--no-save")
    assert result.exit_code == 1 and "is a model alias and a recipe" in result.output
    assert scripted.calls == []


@pytest.mark.parametrize(
    ("name", "body", "args", "member"),
    [
        (RECIPE_NAME, None, ["--diff", "HEAD~1", "--profile", "openrouter"], "profile"),
        (RECIPE_NAME, None, ["--files", "src/*.py"], "needs a diff"),
        ("pooled", "reviewers: [rev-a, rev-b]\npool: true\n", ["--diff", "HEAD~1"], "pool"),
        ("ghost", "reviewers: [rev-a, no-such-member]\n", ["--diff", "HEAD~1"], "no-such-member"),
        (RECIPE_NAME, None, ["--diff", "HEAD~1", "--no-tools"], "tool-less review"),
    ],
)
def test_each_refusal_exits_1_naming_the_recipe(
    repo: Path,
    monkeypatch: pytest.MonkeyPatch,
    name: str,
    body: str | None,
    args: list[str],
    member: str,
) -> None:
    if body is not None:
        _write_recipe(repo, name, body)
    scripted = _scripted(monkeypatch)
    slice_number = None if "--files" in args else "100"
    result = _code(repo, *args, "--model", name, "--no-save", slice_number=slice_number)
    assert result.exit_code == 1
    assert f"recipe '{name}'" in result.output and member in result.output
    assert scripted.calls == []


def test_recipe_name_runs_every_stage_and_saves_one_review_file(
    repo: Path, monkeypatch: pytest.MonkeyPatch, sink: FakeRecipeSink
) -> None:
    scripted = _scripted(monkeypatch)
    result = _code(repo, "--diff", "HEAD~1", "--model", RECIPE_NAME)
    assert result.exit_code == 2, result.output  # FAIL verdict
    assert len(scripted.calls) == 6
    (review_file,) = _review_files(repo)
    ((record, _raw),) = sink.writes
    assert record.review_file == str(review_file) and record.run_id is None


def test_max_builds_the_loop_with_the_recipe_as_reviewer(repo: Path) -> None:
    with (
        patch("squadron.cli.commands.review.run_review_revise", return_value=0) as run,
        patch("squadron.cli.commands.review_revise._require_branch_preconditions"),
    ):
        result = CliRunner().invoke(
            app, ["review", "code", "941", "--max", "1", "--model", RECIPE_NAME]
        )
    assert result.exit_code == 0, result.output
    args = run.call_args.args
    assert (args[0], args[2], args[4]) == (BuiltinReviewTemplate.CODE, RECIPE_NAME, 1)


# --- Task 19: output, exit codes, --no-save -----------------------------------------------


def test_end_to_end_review_file_stage_table_record_and_comb_file_list(
    repo: Path, monkeypatch: pytest.MonkeyPatch, sink: FakeRecipeSink
) -> None:
    scripted = _scripted(monkeypatch)
    result = _code(repo, "--diff", "HEAD~1", "--model", RECIPE_NAME, "-v")
    assert result.exit_code == 2, result.output
    assert "## Recipe" in result.output and "comb rev-a > comb-1" in result.output
    (review_file,) = _review_files(repo)
    text = review_file.read_text(encoding="utf-8")
    assert f"aiModel: {RECIPE_NAME}" in text and "aiRecipe: true" in text
    assert len(sink.writes) == 1
    combs = [c for c in scripted.calls if c.alias.startswith("comb")]
    assert combs and all(c.inputs["changed_files"] == "src/app.py" for c in combs)


def test_one_reviewer_fails_and_nothing_kept_exits_1_with_file_and_record(
    repo: Path, monkeypatch: pytest.MonkeyPatch, sink: FakeRecipeSink
) -> None:
    _scripted(
        monkeypatch, **{"rev-a": [provider_error("quota exceeded")], "comb-1": [comb(("F1", "DROP"))]}
    )
    result = _code(repo, "--diff", "HEAD~1", "--model", RECIPE_NAME)
    assert result.exit_code == 1, result.output
    assert "failed stage review rev-a: quota exceeded" in result.output
    assert len(_review_files(repo)) == 1
    ((record, _raw),) = sink.writes
    assert record.verdict is Verdict.UNKNOWN and record.review_file is not None


def test_sink_failure_prints_result_and_record_not_written(
    repo: Path, monkeypatch: pytest.MonkeyPatch, sink: FakeRecipeSink
) -> None:
    sink.fail_with = MetrologyStoreError
    _scripted(monkeypatch)
    result = _code(repo, "--diff", "HEAD~1", "--model", RECIPE_NAME)
    assert result.exit_code == 2, result.output
    assert "recipe record: not written" in result.output and "b-fail" in result.output


def test_json_output_has_a_single_model_reviews_keys(
    repo: Path, monkeypatch: pytest.MonkeyPatch, sink: FakeRecipeSink
) -> None:
    _scripted(monkeypatch)
    result = _code(repo, "--diff", "HEAD~1", "--model", RECIPE_NAME, "--output", "json", "--no-save")
    document = json.loads(result.stdout)
    assert set(document) == set(review_result([A1]).to_dict())
    assert document["verdict"] == "FAIL"


def test_no_save_writes_no_file_and_a_record_with_no_file(
    repo: Path, monkeypatch: pytest.MonkeyPatch, sink: FakeRecipeSink
) -> None:
    _scripted(monkeypatch)
    _code(repo, "--diff", "HEAD~1", "--model", RECIPE_NAME, "--no-save")
    assert _review_files(repo) == []
    ((record, _raw),) = sink.writes
    assert record.review_file is None


# --- Slice 437: the shipped haiku-line-pass recipe, end to end -----------------------------

LINE_PASS = "haiku-line-pass"
STEP_RULES = "Project rule: prefer early returns."
CORRECT = ReviewCategory.CORRECTNESS.value
DEBT = ReviewCategory.TEST_DEBT.value
X_GATE = review_finding("x-gate", Severity.CONCERN, CORRECT)
X_DEBT = review_finding("x-debt", Severity.CONCERN, DEBT)
H_GATE = review_finding("h-gate", Severity.FAIL, CORRECT)
H_OTHER = review_finding("h-other", Severity.CONCERN, ReviewCategory.OTHER.value)


def _line_pass_script() -> dict[str, list[Scripted]]:
    return {
        "haiku-xhigh": [review_result([X_GATE, X_DEBT])],
        "haiku": [
            review_result([H_GATE, H_OTHER], Verdict.FAIL),
            review_result([], Verdict.PASS, raw='{"groups": [["A1", "B1"]]}'),
        ],
    }


def _run_line_pass(repo: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Any, ScriptedReviewCall]:
    (repo / "step.rules.md").write_text(STEP_RULES, encoding="utf-8")
    scripted = ScriptedReviewCall(_line_pass_script())
    monkeypatch.setattr(recipe_review, "run_review_with_profile", scripted)
    result = _code(
        repo, "--diff", "HEAD~1", "--model", LINE_PASS, "--rules", str(repo / "step.rules.md")
    )
    return result, scripted


def test_line_pass_recipe_review_file_record_and_calls(
    repo: Path, monkeypatch: pytest.MonkeyPatch, sink: FakeRecipeSink
) -> None:
    result, scripted = _run_line_pass(repo, monkeypatch)
    assert result.exit_code == 2, result.output
    (review_file,) = _review_files(repo)
    text = review_file.read_text(encoding="utf-8")
    assert "## Recipe" in text and "review haiku-xhigh" in text and "review haiku " in text
    stage_rows = [line for line in text.splitlines() if line.startswith("| review ")]
    assert len(stage_rows) == 2  # two review rows, no comb rows
    assert NOT_GATING_HEADING in text
    table = text.split(NOT_GATING_HEADING, 1)[1].split("\n## ", 1)[0]
    assert len([line for line in table.splitlines() if line.startswith("| haiku")]) == 2
    ((record, _raw),) = sink.writes
    assert record.keep_categories is not None and ReviewCategory.CORRECTNESS in record.keep_categories
    findings = text.split("## Findings", 1)[1]
    assert findings.count("### [") == 1 and "### [FAIL] h-gate" in findings
    assert 'Also raised by haiku-xhigh: "x-gate"' in findings and "x-gate detail" in findings
    by_alias = {call.alias: call for call in scripted.calls if call.template == "code"}
    assert by_alias["haiku"].no_tools is True
    shipped_rules = (shipped_recipes_dir() / "line-pass.rules.md").read_text(encoding="utf-8")
    rules = by_alias["haiku"].rules_content
    assert rules is not None and STEP_RULES in rules
    assert rules.endswith(f"{RULES_SEPARATOR}{shipped_rules}")
    assert by_alias["haiku-xhigh"].rules_content is not None
    assert shipped_rules not in (by_alias["haiku-xhigh"].rules_content or "")


def test_line_pass_review_ingest_records_no_not_gating_finding(
    repo: Path, monkeypatch: pytest.MonkeyPatch, sink: FakeRecipeSink, tmp_path: Path
) -> None:
    _run_line_pass(repo, monkeypatch)
    (review_file,) = _review_files(repo)
    store = MetrologyStore(tmp_path / "ingest-store")
    ingest_reviews(PROJECT, repo, [review_file], store, IngestResult())
    (record,) = store.list_code_reviews(PROJECT)
    summaries = " ".join(finding.summary for finding in record.findings)
    assert summaries == "h-gate"  # x-gate is merged into it
    assert "x-debt" not in summaries and "h-other" not in summaries


def test_code_review_of_a_diff_with_no_model_runs_the_default_recipe(
    repo: Path, monkeypatch: pytest.MonkeyPatch, sink: FakeRecipeSink
) -> None:
    script = {"sonnet-high": [review_result([H_GATE, X_DEBT], Verdict.FAIL)]}
    scripted = ScriptedReviewCall(script)
    monkeypatch.setattr(recipe_review, "run_review_with_profile", scripted)
    result = _code(repo, "--diff", "HEAD~1")
    assert result.exit_code == 2, result.output
    assert [call.alias for call in scripted.calls] == ["sonnet-high"]
    ((record, _raw),) = sink.writes
    assert record.keep_categories is not None
    (review_file,) = _review_files(repo)
    findings = review_file.read_text(encoding="utf-8").split("## Findings", 1)[1]
    assert "h-gate" in findings and "x-debt" not in findings


def test_max_with_no_model_builds_the_loop_with_the_default_recipe(repo: Path) -> None:
    with (
        patch("squadron.cli.commands.review.run_review_revise", return_value=0) as run,
        patch("squadron.cli.commands.review_revise._require_branch_preconditions"),
    ):
        result = CliRunner().invoke(app, ["review", "code", "941", "--max", "1"])
    assert result.exit_code == 0, result.output
    assert run.call_args.args[2] == CODE_REVIEW_RECIPE


@pytest.mark.parametrize(
    ("args", "slice_number"),
    [
        (["--files", "*.py"], None),  # no diff
        (["--diff", "HEAD~1", "--no-tools"], "100"),
        (["--diff", "HEAD~1", "--profile", "sdk"], "100"),
    ],
)
def test_code_review_the_recipe_cannot_run_uses_its_model_alone(
    repo: Path, monkeypatch: pytest.MonkeyPatch, args: list[str], slice_number: str | None
) -> None:
    scripted = ScriptedReviewCall(_line_pass_script())
    monkeypatch.setattr(recipe_review, "run_review_with_profile", scripted)
    with patch(
        "squadron.cli.commands.review._execute_review",
        new_callable=AsyncMock,
        return_value=review_result([]),
    ) as single:
        result = _code(repo, *args, "--no-save", slice_number=slice_number)
    assert result.exit_code == 0, result.output
    assert scripted.calls == []
    expected_model, _profile = aliases.resolve_model_alias(CODE_REVIEW_MODEL)
    assert single.call_args.args[3] == expected_model


@pytest.mark.parametrize("template", ["slice", "tasks"])
def test_line_pass_is_refused_on_document_reviews_with_no_call(
    repo: Path, monkeypatch: pytest.MonkeyPatch, template: str
) -> None:
    scripted = ScriptedReviewCall(_line_pass_script())
    monkeypatch.setattr(recipe_review, "run_review_with_profile", scripted)
    for name in (
        "project-documents/user/slices/100-slice.fixture.md",
        "project-documents/user/architecture/100-arch.fixture.md",
        "project-documents/user/tasks/100-tasks.fixture.md",
    ):
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        (repo / name).write_text("# document\n", encoding="utf-8")
    monkeypatch.chdir(repo)
    with_documents = SliceInfo(
        **{
            **SLICE,
            "arch_file": "project-documents/user/architecture/100-arch.fixture.md",
            "task_files": ["100-tasks.fixture.md"],
        }
    )
    with patch("squadron.cli.commands.review._resolve_slice_number", return_value=with_documents):
        result = CliRunner().invoke(
            app, ["review", template, "100", "--cwd", str(repo), "--model", LINE_PASS, "--no-save"]
        )
    assert result.exit_code == 1
    assert f"recipe '{LINE_PASS}'" in result.output and f"template '{template}'" in result.output
    assert scripted.calls == []


def test_tools_false_reviewer_on_a_provider_that_keeps_its_tools_exits_1_with_no_call(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _write_recipe(repo, "nt", "reviewers: [rev-a]\nreviewer_options:\n  rev-a: {tools: false}\n")
    scripted = _scripted(monkeypatch)
    provider = MagicMock()
    provider.capabilities = ProviderCapabilities(can_read_files=True, honors_empty_tools=False)
    with patch("squadron.pipeline.actions.tool_support.get_provider", return_value=provider):
        result = _code(repo, "--diff", "HEAD~1", "--model", "nt", "--no-save")
    assert result.exit_code == 1
    assert "reviewer_options.rev-a.tools: false" in result.output
    assert scripted.calls == []


# --- Slice 435: the dedupe alias is a recipe member --------------------------------------

DEDUPE_RECIPE = "reviewers: [rev-a]\nreviewer_options:\n  rev-a: {repeat: 2}\n"


def _slice(repo: Path, monkeypatch: pytest.MonkeyPatch, *args: str) -> Any:
    arch = "project-documents/user/architecture/100-arch.fixture.md"
    for name in (SLICE["design_file"], arch):
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        (repo / name).write_text("# document\n", encoding="utf-8")
    monkeypatch.chdir(repo)
    with_arch = SliceInfo(**{**SLICE, "arch_file": arch})
    with patch("squadron.cli.commands.review._resolve_slice_number", return_value=with_arch):
        return CliRunner().invoke(app, ["review", "slice", "100", "--cwd", str(repo), *args])


def test_unknown_dedupe_alias_exits_1_naming_it_with_no_call(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _write_recipe(repo, "dd", f"{DEDUPE_RECIPE}dedupe: no-such-dedupe\n")
    scripted = _scripted(monkeypatch)
    result = _slice(repo, monkeypatch, "--model", "dd", "--no-save")
    assert result.exit_code == 1
    assert "dedupe 'no-such-dedupe'" in result.output
    assert scripted.calls == []


def test_dedupe_alias_on_a_provider_that_keeps_its_tools_exits_1_with_no_call(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _write_recipe(repo, "dd", f"{DEDUPE_RECIPE}dedupe: comb-1\n")
    scripted = _scripted(monkeypatch)
    provider = MagicMock()
    provider.capabilities = ProviderCapabilities(can_read_files=True, honors_empty_tools=False)
    with patch("squadron.pipeline.actions.tool_support.get_provider", return_value=provider):
        result = _slice(repo, monkeypatch, "--model", "dd", "--no-save")
    assert result.exit_code == 1
    assert "dedupe: comb-1" in result.output
    assert scripted.calls == []


def test_x2_recipe_writes_the_shared_review_structure(
    repo: Path, monkeypatch: pytest.MonkeyPatch, sink: FakeRecipeSink
) -> None:
    """Interface parity with the pipeline review step (slice 435, Task 16)."""
    from tests.recipes import x2_support

    scripted = ScriptedReviewCall(x2_support.x2_script())
    monkeypatch.setattr(recipe_review, "run_review_with_profile", scripted)
    x2_support.write_documents(repo)
    monkeypatch.chdir(repo)
    with patch(
        "squadron.cli.commands.review._resolve_slice_number", return_value=x2_support.SLICE_INFO
    ):
        result = CliRunner().invoke(
            app, ["review", "slice", "100", "--cwd", str(repo), "--model", x2_support.X2]
        )
    assert result.exit_code == 2, result.output  # the merged findings hold a FAIL
    (review_file,) = _review_files(repo)
    text = review_file.read_text(encoding="utf-8")
    rows = x2_support.recipe_rows(text)
    assert [row.split(" | ")[0].removeprefix("| ") for row in rows] == x2_support.STAGE_LABELS
    assert rows == x2_support.RECIPE_ROWS
    assert x2_support.finding_titles(text) == x2_support.FINDING_TITLES


# --- Slice 953: the shipped haiku-line-pass-verified recipe, end to end --------------------


def _run_verified(repo: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Any, ScriptedReviewCall]:
    scripted = ScriptedReviewCall(verified_script())
    monkeypatch.setattr(recipe_review, "run_review_with_profile", scripted)
    result = _code(repo, "--diff", "HEAD~1", "--model", LINE_PASS_VERIFIED)
    return result, scripted


def test_verified_recipe_saves_the_verify_rows_and_the_disputed_finding(
    repo: Path, monkeypatch: pytest.MonkeyPatch, sink: FakeRecipeSink
) -> None:
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    _, scripted = _run_verified(repo, monkeypatch)
    assert [c.alias for c in scripted.calls if c.alias in ("sol-r", "opus-high")] == [
        "sol-r",
        "opus-high",
    ]
    (review_file,) = _review_files(repo)
    text = review_file.read_text(encoding="utf-8")
    recipe_section, findings = text.split("## Findings", 1)
    assert "| verify haiku-xhigh > sol-r |" in recipe_section
    assert "| verify haiku-xhigh > sol-r > opus-high |" in recipe_section
    table = recipe_section.split(NOT_GATING_HEADING, 1)[1]
    (row,) = [line for line in table.splitlines() if DISPUTED.title in line]
    assert "sol-r: because" in row and "opus-high: because" in row
    assert CONFIRMED.title in findings and DISPUTED.title not in findings


def test_verified_review_ingest_records_no_disputed_finding(
    repo: Path, monkeypatch: pytest.MonkeyPatch, sink: FakeRecipeSink, tmp_path: Path
) -> None:
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    _run_verified(repo, monkeypatch)
    (review_file,) = _review_files(repo)
    store = MetrologyStore(tmp_path / "ingest-store")
    ingest_reviews(PROJECT, repo, [review_file], store, IngestResult())
    (record,) = store.list_code_reviews(PROJECT)
    assert [finding.summary for finding in record.findings] == [CONFIRMED.title]


def test_verified_recipe_without_the_verifier_key_exits_1_with_no_call(
    repo: Path, monkeypatch: pytest.MonkeyPatch, sink: FakeRecipeSink
) -> None:
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    result, scripted = _run_verified(repo, monkeypatch)
    assert result.exit_code == 1, result.output
    assert "OPENROUTER_API_KEY" in result.output
    assert scripted.calls == [] and sink.writes == []
