"""``sq review outcome show`` and ``set`` (955 D5), over an in-memory store."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.review.outcomes.vocabulary import AuthorOutcome, FixCheck, OutcomeSource
from tests.metrology.outcome_store_fake import FakeOutcomeStore
from tests.metrology.review_outcome_builders import outcome_finding, save_record
from tests.pipeline.actions.review_outcome_support import REVIEW_FILE, project_repo

_MODULE = "squadron.cli.commands.review_outcome"


@pytest.fixture
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    root = project_repo(tmp_path)
    monkeypatch.chdir(root)
    return root


@pytest.fixture
def store(repo: Path, monkeypatch: pytest.MonkeyPatch) -> FakeOutcomeStore:
    fake = FakeOutcomeStore()
    monkeypatch.setattr(f"{_MODULE}.metrology_outcome_store", lambda cwd: fake)
    return fake


def _run(*args: str) -> tuple[int, str]:
    result = CliRunner().invoke(app, ["review", "outcome", *args])
    return result.exit_code, result.output


def _set(number: int, outcome: str) -> tuple[int, str]:
    return _run("set", REVIEW_FILE, str(number), outcome, "--reason", "because")


def test_show_lists_records_oldest_first_and_prints_json(repo: Path, store: FakeOutcomeStore) -> None:
    answered = outcome_finding(
        1, outcome=AuthorOutcome.WRONG, source=OutcomeSource.REVISER, reason="no"
    )
    save_record(repo, store, "run-b", 2, outcome_finding(1))
    save_record(repo, store, "run-a", 1, answered)

    code, output = _run("show", REVIEW_FILE)
    assert code == 0
    assert output.index("run-a") < output.index("run-b")
    assert "1. CONCERN title 1 (app.py:1)" in output
    assert "wrong [reviser] - no" in output
    assert "unanswered" in output

    code, output = _run("show", REVIEW_FILE, "--json")
    assert code == 0
    assert [r["run_id"] for r in json.loads(output)] == ["run-a", "run-b"]


def test_set_replaces_unknown(repo: Path, store: FakeOutcomeStore) -> None:
    unknown = outcome_finding(
        1,
        outcome=AuthorOutcome.UNKNOWN,
        source=OutcomeSource.REVISER,
        answer_text="Finding 1: resolved",
    )
    save_record(repo, store, "run-a", 1, unknown)

    code, _ = _set(1, "fixed")

    assert code == 0
    (finding,) = store.records["run-a"].findings
    assert (finding.outcome, finding.reason) == (AuthorOutcome.FIXED, "because")
    assert (finding.source, finding.fix_check) == (OutcomeSource.AFTER_RUN, FixCheck.NOT_CHECKED)
    assert finding.answer_text is None


def test_set_refuses_a_revisers_answer(repo: Path, store: FakeOutcomeStore) -> None:
    answered = outcome_finding(1, outcome=AuthorOutcome.INTENDED, source=OutcomeSource.REVISER)
    save_record(repo, store, "run-a", 1, answered)

    code, output = _set(1, "wrong")

    assert code == 1
    assert "reviser" in output and "intended" in output
    assert store.records["run-a"].findings[0].outcome is AuthorOutcome.INTENDED


def test_set_writes_the_newest_record(repo: Path, store: FakeOutcomeStore) -> None:
    save_record(repo, store, "run-a", 1, outcome_finding(1))
    save_record(repo, store, "run-b", 2, outcome_finding(1))

    assert _set(1, "not-worth-fixing")[0] == 0

    assert store.records["run-a"].findings[0].outcome is AuthorOutcome.UNANSWERED
    assert store.records["run-b"].findings[0].outcome is AuthorOutcome.NOT_WORTH_FIXING


@pytest.mark.parametrize(("number", "has_record"), [(7, True), (1, False)])
def test_set_without_the_finding_exits_1_and_writes_nothing(
    repo: Path, store: FakeOutcomeStore, number: int, has_record: bool
) -> None:
    if has_record:
        save_record(repo, store, "run-a", 1, outcome_finding(1))
    before = {k: r.model_dump() for k, r in store.records.items()}

    assert _set(number, "wrong")[0] == 1
    assert {k: r.model_dump() for k, r in store.records.items()} == before


def test_set_refuses_an_outcome_outside_the_four(repo: Path, store: FakeOutcomeStore) -> None:
    save_record(repo, store, "run-a", 1, outcome_finding(1))

    assert _set(1, "unanswered")[0] != 0
    assert store.records["run-a"].findings[0].outcome is AuthorOutcome.UNANSWERED


def test_no_project_identity_exits_1(
    store: FakeOutcomeStore, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    bare = tmp_path / "bare"
    bare.mkdir()
    # A directory inside the fixture repo would inherit its identity.
    monkeypatch.setenv("GIT_DIR", str(bare / "none"))
    monkeypatch.chdir(bare)

    code, output = _run("show", REVIEW_FILE)

    assert code == 1
    assert "Error:" in output


def test_set_json_prints_the_finding_as_show_does(repo: Path, store: FakeOutcomeStore) -> None:
    save_record(repo, store, "run-a", 1, outcome_finding(1))
    save_record(repo, store, "run-b", 2, outcome_finding(1), outcome_finding(2))
    args = ["review", "outcome", "set", REVIEW_FILE, "2", "fixed", "--reason", "done", "--json"]

    result = CliRunner().invoke(app, args)

    assert result.exit_code == 0
    newest = json.loads(_run("show", REVIEW_FILE, "--json")[1])[-1]
    (recorded,) = [f for f in newest["findings"] if f["number"] == 2]
    assert json.loads(result.stdout) == recorded
    assert (recorded["outcome"], recorded["reason"]) == ("fixed", "done")


def test_set_json_refused_prints_nothing_on_stdout(repo: Path, store: FakeOutcomeStore) -> None:
    args = ["review", "outcome", "set", REVIEW_FILE, "1", "fixed", "--reason", "done", "--json"]
    result = CliRunner().invoke(app, args)
    assert result.exit_code == 1
    assert result.stdout == ""
    assert "no outcome record" in result.stderr


@pytest.mark.parametrize("text", ["---\ndocType: review\nverdict: PASS\n---\n", "notes\n"])
def test_show_warns_when_the_file_holds_another_review(
    repo: Path, store: FakeOutcomeStore, text: str
) -> None:
    save_record(repo, store, "run-a", 1, outcome_finding(1))
    path = repo / REVIEW_FILE
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")

    result = CliRunner().invoke(app, ["review", "outcome", "show", REVIEW_FILE, "--json"])

    assert result.exit_code == 0
    assert [r["run_id"] for r in json.loads(result.stdout)] == ["run-a"]
    assert result.stderr.startswith("Warning: ")
