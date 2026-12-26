"""``sq review show`` (slice 483 D7)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from click.testing import Result
from typer.testing import CliRunner

from squadron.cli.app import app
from tests.metrology.outcome_store_fake import FakeOutcomeStore
from tests.metrology.review_outcome_builders import outcome_finding, save_record
from tests.pipeline.actions.review_outcome_support import REVIEW_FILE, project_repo

_REVIEW = """---
docType: review
reviewType: code
verdict: CONCERNS
dateCreated: 20260102
findings:
  - id: F001
    severity: concern
    category: bug
    summary: "title 1"
---

# Review: code

[bold] is not markup.
"""


@pytest.fixture
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    root = project_repo(tmp_path)
    monkeypatch.chdir(root)
    path = root / REVIEW_FILE
    path.parent.mkdir(parents=True)
    path.write_text(_REVIEW, encoding="utf-8")
    return root


@pytest.fixture
def store(monkeypatch: pytest.MonkeyPatch) -> FakeOutcomeStore:
    fake = FakeOutcomeStore()
    monkeypatch.setattr("squadron.cli.commands.review_show.metrology_outcome_store", lambda cwd: fake)
    return fake


def _show(*args: str) -> Result:
    return CliRunner().invoke(app, ["review", "show", *args])


def test_the_text(repo: Path, store: FakeOutcomeStore) -> None:
    result = _show(REVIEW_FILE)
    assert result.exit_code == 0
    assert result.stdout == "# Review: code\n\n[bold] is not markup.\n"


def test_the_json_has_the_recorded_outcome(repo: Path, store: FakeOutcomeStore) -> None:
    save_record(repo, store, "rout-a", 1, outcome_finding(1))
    result = _show(REVIEW_FILE, "--json")
    assert result.exit_code == 0
    document = json.loads(result.stdout)
    assert document["review_file"] == str(repo / REVIEW_FILE)
    assert (document["verdict"], document["date"]) == ("CONCERNS", "20260102")
    entry = store.records["rout-a"].findings[0].model_dump(mode="json")
    assert document["findings"][0]["outcome"] == entry
    assert document["untrusted_text"] == ["findings", "text"]


@pytest.mark.parametrize("flags", [[], ["--json"]])
def test_another_file_exits_1(repo: Path, store: FakeOutcomeStore, flags: list[str]) -> None:
    result = _show("app.py", *flags)
    assert result.exit_code == 1
    assert result.stdout == ""
    assert result.stderr == "Error: app.py is not a saved Markdown review\n"
