"""``read_review`` (slice 483 D4, D7): ``sq review show --json``, with the text cut."""

from __future__ import annotations

import logging
from pathlib import Path

import pytest

from squadron.mcp_server.review_tools import TEXT_LIMIT
from squadron.mcp_server.tool_spec import ToolErrorKind
from squadron.metrology.review_outcome_store import metrology_outcome_store
from tests.cli.background.support import Scratch
from tests.conftest import run_test_git
from tests.mcp_server.support import connected_to_squadron, save_review_file
from tests.metrology.review_outcome_builders import outcome_finding, save_record
from tests.pipeline.actions.review_outcome_support import REVIEW_FILE


@pytest.fixture
def project(scratch: Scratch) -> Path:
    """The scratch project with an identity and a saved review of one finding."""
    run_test_git(scratch.project, "remote", "add", "origin", "https://example.com/a/b.git")
    save_review_file(scratch.project)
    return scratch.project


@pytest.mark.parametrize("recorded", [True, False])
@pytest.mark.parametrize("absolute", [True, False])
async def test_it_equals_the_command(
    scratch: Scratch, project: Path, recorded: bool, absolute: bool
) -> None:
    if recorded:
        store = metrology_outcome_store(str(project))
        save_record(project, store, "rout-a", 1, outcome_finding(1))
    path = str(project / REVIEW_FILE) if absolute else REVIEW_FILE
    printed = scratch.run_sq("review", "show", path, "--json").document
    async with connected_to_squadron() as caller:
        document = await caller.call("read_review", directory=str(project), review_file=path)
    assert document == printed
    (finding,) = document["findings"]
    assert (finding["outcome"] is not None) is recorded


async def test_another_file_is_not_shown(tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
    (tmp_path / ".env").write_text("API_KEY=private-value\n")
    with caplog.at_level(logging.DEBUG):
        async with connected_to_squadron() as caller:
            for path in (".env", "missing.md"):
                result = await caller.result("read_review", directory=str(tmp_path), review_file=path)
                assert result.is_error
                kind = result.structured_content["failure"]["kind"]
                assert kind == ToolErrorKind.REVIEW_UNREADABLE
                assert "private-value" not in result.model_dump_json()
    assert "private-value" not in caplog.text


async def test_a_project_without_an_identity(temp_git_repo: Path) -> None:
    save_review_file(temp_git_repo)
    async with connected_to_squadron() as caller:
        document = await caller.call(
            "read_review", directory=str(temp_git_repo), review_file=REVIEW_FILE
        )
    assert document["verdict"] == "CONCERNS"
    assert document["outcomes_error"]


async def test_a_long_text_is_cut_and_the_findings_are_not(tmp_path: Path) -> None:
    save_review_file(tmp_path, findings=300, text="x" * (TEXT_LIMIT + 1))
    async with connected_to_squadron() as caller:
        document = await caller.call("read_review", directory=str(tmp_path), review_file=REVIEW_FILE)
    assert document["text"] == "x" * TEXT_LIMIT
    assert document["text_truncated"] is True
    assert len(document["findings"]) == 300
