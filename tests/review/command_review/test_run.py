"""``run_command_review``: what is sent and what comes back (slice 957 Task 8)."""

from __future__ import annotations

import inspect
import json
import logging
from pathlib import Path

import pytest

from squadron.core.models import Effort
from squadron.integrations.context_forge import DOCS_ROOT
from squadron.review.command_review.run import run_command_review
from squadron.review.git_utils import EmptyScopeCase, EmptyScopeError
from squadron.review.models import CommandRun, Severity, Verdict, VerdictSource
from squadron.review.review_client import run_review_with_profile
from tests.providers.sdk.command_streams import CommandStream, command_stream, recorded_version
from tests.providers.sdk.scripted_client import ScriptedClient
from tests.review.command_review.support import (
    CITED_FILE,
    MODEL,
    RANGE,
    answered,
    commit_files,
    finding,
    review,
)

_DOC_FILE = f"{DOCS_ROOT}/user/tool.py"


def test_it_is_called_like_the_ordinary_review() -> None:
    assert inspect.signature(run_command_review) == inspect.signature(run_review_with_profile)


async def test_a_good_run_is_a_review(changed_repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    client = ScriptedClient(command_stream(CommandStream.GOOD)).install(monkeypatch)

    result = await review(changed_repo)

    assert client.queries[0].startswith("/code-review high ")
    assert client.options[0].cwd == str(changed_repo)
    assert client.disconnects == 1
    assert result.findings
    assert all(f.location_verified and f.category for f in result.findings)
    assert result.findings[0].location == f"{CITED_FILE}:5"
    assert (result.verdict, result.verdict_source) == (Verdict.CONCERNS, VerdictSource.DERIVED)
    assert json.loads(result.raw_output)["diff_read"] is True
    assert (result.model, result.requested_model, result.profile) == (MODEL, MODEL, "sdk")
    assert (result.effort, result.setting_sources) == (Effort.high, "none")
    assert result.command == CommandRun("code-review", Effort.high, recorded_version())
    assert result.cost_usd and result.duration_seconds is not None and result.turns
    assert result.tools_given == ["read_file", "grep", "list_files", "bash"]
    assert (result.categories_normalized, result.injected_files) == (True, ())
    assert "command" not in result.to_dict()


async def test_no_findings_is_a_pass(changed_repo: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    ScriptedClient(answered(findings=[])).install(monkeypatch)

    result = await review(changed_repo)

    assert (result.verdict, result.findings) == (Verdict.PASS, [])


async def test_a_line_past_the_end_of_the_file_is_not_verified(
    changed_repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    findings = [finding(line=900), finding(line=None, severity="nit")]
    ScriptedClient(answered(findings=findings)).install(monkeypatch)

    result = await review(changed_repo)

    assert [f.location_verified for f in result.findings] == [False, None]
    assert [f.severity for f in result.findings] == [Severity.CONCERN, Severity.NOTE]


@pytest.mark.parametrize(
    ("changed", "docs_excluded"),
    [
        ((CITED_FILE, "config.yaml", _DOC_FILE), True),
        ((_DOC_FILE, "notes.md"), False),
        ((CITED_FILE, "config.yaml"), False),
    ],
    ids=["docs and code", "only docs", "no docs root"],
)
async def test_what_the_command_leaves_out(
    temp_git_repo: Path,
    patch_config_paths: dict[str, Path],
    monkeypatch: pytest.MonkeyPatch,
    changed: tuple[str, ...],
    docs_excluded: bool,
) -> None:
    commit_files(temp_git_repo, *changed)
    client = ScriptedClient(answered(findings=[])).install(monkeypatch)

    await review(temp_git_repo)

    sent = client.queries[0].split()
    assert ":!*.md" in sent
    assert ":!*.yaml" not in sent
    assert (f":!{DOCS_ROOT}" in sent) is docs_excluded


async def test_a_later_round_and_a_ruling_reach_the_command(
    changed_repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    client = ScriptedClient(answered(findings=[])).install(monkeypatch)

    await review(
        changed_repo, {"earlier_findings": "- [CONCERN] a.py:1 The guard is gone"}, ruling="Keep it."
    )

    assert "The guard is gone" in client.queries[0]
    assert "Keep it." in client.queries[0]


@pytest.mark.parametrize(
    ("changed", "diff", "case"),
    [
        (CITED_FILE, "HEAD..HEAD", EmptyScopeCase.NO_CHANGES),
        (CITED_FILE, "nowhere..HEAD", EmptyScopeCase.UNCOMPUTABLE),
        ("notes.md", RANGE, EmptyScopeCase.ALL_EXCLUDED),
        ("config.yaml", RANGE, EmptyScopeCase.ALL_EXCLUDED),
    ],
)
async def test_a_range_with_nothing_to_review(
    temp_git_repo: Path,
    patch_config_paths: dict[str, Path],
    monkeypatch: pytest.MonkeyPatch,
    changed: str,
    diff: str,
    case: EmptyScopeCase,
) -> None:
    commit_files(temp_git_repo, changed)
    client = ScriptedClient().install(monkeypatch)

    with pytest.raises(EmptyScopeError) as caught:
        await review(temp_git_repo, {"diff": diff})

    assert caught.value.case is case
    assert client.options == []


async def test_the_callers_tools_and_rules_do_not_reach_it(
    changed_repo: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    client = ScriptedClient(answered(findings=[])).install(monkeypatch)

    with caplog.at_level(logging.INFO, logger="squadron.review.command_review.run"):
        await review(changed_repo, allowed_tools=["read_file"], rules_content="Use tabs everywhere.")

    warnings = [r.getMessage() for r in caplog.records if r.levelno == logging.WARNING]
    assert len(warnings) == 1 and "allowed_tools" in warnings[0]
    assert "0 of the command's 4 tool call(s) failed or were refused" in caplog.text
    assert client.options[0].tools == ["Read", "Grep", "Glob", "Bash"]
    assert "tabs" not in client.queries[0]
    with pytest.raises(ValueError, match="cannot run without"):
        await review(changed_repo, no_tools=True)
