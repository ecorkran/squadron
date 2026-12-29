"""``round_scope: unreviewed`` through ``ReviewAction``, in a real repository (slice 204 D2, D7)."""

from __future__ import annotations

import dataclasses
import logging
from datetime import date
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

from squadron.pipeline.actions import ActionType
from squadron.pipeline.actions.review_rounds import (
    RANGE_END_KEY,
    REVIEWED_TREE_KEY,
    RoundScopeError,
    require_diff,
)
from squadron.pipeline.actions.review_unreviewed import plan_unreviewed
from squadron.pipeline.branch_ops import MERGED_OUTPUT, MergeOutcome
from squadron.pipeline.loop_accept import stamp_pm_acceptance
from squadron.pipeline.models import SKIPPED_KEY, ActionResult
from squadron.review.addressed.judge import JudgeLegResult
from squadron.review.code_content import unreviewed_files
from squadron.review.models import ReviewFinding, Severity, Verdict
from squadron.review.rounds.earlier import EARLIER_FINDINGS_INPUT
from squadron.review.rounds.scope import RoundScope
from squadron.review.saved_review import read_saved_review
from squadron.review.templates import get_template, load_all_templates
from tests.conftest import run_test_git
from tests.pipeline.actions.slice_review_support import (
    reviewed,
    run_slice_review,
    slice_review_context,
)
from tests.pipeline.merge_support import (
    BRANCH,
    MISSING_TREE,
    REVIEW_PATH,
    SLICE_INFO,
    commit,
    commit_on_main,
    slice_repo,
    tree,
    write_review,
)

_ROUNDS = "squadron.pipeline.actions.review_rounds"
_CHANGED = "one = 10\ntwo = 2\nthree = 3\n"


@pytest.fixture
def repo(temp_git_repo: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setattr("squadron.review.git_utils.resolve_diff_base", lambda *_a, **_k: "main")
    return slice_repo(temp_git_repo)


@pytest.fixture
def judge(monkeypatch: pytest.MonkeyPatch) -> AsyncMock:
    """The open check's judge, which settles nothing: every earlier finding stays open."""
    judge = AsyncMock(return_value=JudgeLegResult())
    monkeypatch.setattr("squadron.pipeline.actions.review_open_check.judge_residue", judge)
    return judge


def _finding(title: str = "the first defect", location: str = "slice.py:1") -> ReviewFinding:
    return ReviewFinding(
        severity=Severity.FAIL,
        title=title,
        description=f"{title} in detail",
        category="correctness",
        location=location,
        location_verified=True,
    )


async def _first_review(repo: Path, *findings: ReviewFinding, scope: str = "changes") -> ActionResult:
    """A whole-slice review, saved and committed as the revise loop leaves it."""
    reviewer = AsyncMock(side_effect=lambda *_a, **_k: reviewed(findings))
    result, _ = await run_slice_review(slice_review_context(repo, round_scope=scope), reviewer)
    assert result.success, result.error
    commit(repo, {}, "the review")
    return result


async def _difference(
    repo: Path, earlier: ActionResult | None, *findings: ReviewFinding, **params: object
) -> tuple[ActionResult, AsyncMock]:
    context = slice_review_context(repo, earlier, **{"round_scope": "unreviewed", **params})
    reviewer = AsyncMock(side_effect=lambda *_a, **_k: reviewed(findings))
    return await run_slice_review(context, reviewer)


def _sent(reviewer: AsyncMock) -> dict[str, str]:
    """The inputs of the one review call."""
    reviewer.assert_awaited_once()
    return reviewer.await_args.args[1]  # type: ignore[union-attr]


def _shown(repo: Path, reviewer: AsyncMock) -> list[str]:
    """The files in the diff the reviewer is given, its template's exclusions applied."""
    excluded = reviewer.await_args.args[0].diff_exclude_patterns or []  # type: ignore[union-attr]
    pathspecs = ["--", ".", *(f":!{pattern}" for pattern in excluded)] if excluded else []
    diff = _sent(reviewer)["diff"]
    return run_test_git(repo, "diff", "--name-only", diff, *pathspecs).splitlines()


def _titles(result: ActionResult) -> list[object]:
    return [finding["summary"] for finding in result.findings]  # type: ignore[index]


# --- nothing to review --------------------------------------------------------------------


@pytest.mark.asyncio
@pytest.mark.parametrize("accepted", [False, True])
async def test_without_unreviewed_code_the_review_is_skipped(repo: Path, accepted: bool) -> None:
    first = await _first_review(repo, _finding())
    if accepted:
        assert stamp_pm_acceptance(first, str(repo), today=date(2026, 1, 3))
    commit(repo, {"DEVLOG.md": "# Log\n"})
    before = (repo / REVIEW_PATH).read_bytes()
    context = slice_review_context(repo, first, round_scope="unreviewed")

    result, reviewer = await run_slice_review(context)

    assert (result.success, result.verdict) == (True, None)
    assert result.outputs == {SKIPPED_KEY: "no code has changed since the last review"}
    assert (repo / REVIEW_PATH).read_bytes() == before
    reviewer.assert_not_awaited()
    resolver = context.resolver
    assert isinstance(resolver, MagicMock)
    assert resolver.mock_calls == []


@pytest.mark.asyncio
async def test_a_merged_branch_is_not_reviewed(repo: Path) -> None:
    merged = ActionResult(
        success=True, action_type=ActionType.BRANCH, outputs={MERGED_OUTPUT: MergeOutcome.ALREADY}
    )
    result, reviewer = await _difference(repo, merged)

    assert result.outputs == {SKIPPED_KEY: "the slice branch is already merged"}
    reviewer.assert_not_awaited()


# --- the difference -----------------------------------------------------------------------


@pytest.mark.asyncio
@pytest.mark.parametrize("name", ["pyproject.toml", "deploy.yaml", "slice.py"])
async def test_only_the_changed_file_is_shown_whatever_its_type(repo: Path, name: str) -> None:
    first = await _first_review(repo)
    end = commit(repo, {name: "changed = 1\n"})

    result, reviewer = await _difference(repo, first)

    assert result.success, result.error
    assert _shown(repo, reviewer) == [name]
    assert result.metadata[REVIEWED_TREE_KEY] == end
    saved = read_saved_review(repo / REVIEW_PATH)
    assert saved["reviewed_tree"] == end
    assert unreviewed_files(end, BRANCH, "main", str(repo)) == []
    archive = (repo / REVIEW_PATH).parent / "archive" / Path(REVIEW_PATH).name
    assert read_saved_review(archive)["reviewed_tree"] == first.metadata[REVIEWED_TREE_KEY]


@pytest.mark.asyncio
async def test_a_file_outside_the_project_is_shown_and_vouched_for(repo: Path) -> None:
    project = repo / "app"
    commit(repo, {"app/main.py": "main = 1\n"})
    first = await _first_review(project)
    end = commit(repo, {"slice.py": _CHANGED})

    result, reviewer = await _difference(project, first)

    assert _shown(project, reviewer) == ["slice.py"]
    assert result.metadata[REVIEWED_TREE_KEY] == end


@pytest.mark.asyncio
async def test_after_a_catch_up_the_targets_files_are_neither_shown_nor_measured(
    repo: Path, judge: AsyncMock
) -> None:
    # With ``whole`` a finding on a file the slice did not change still gates.
    first = await _first_review(repo, _finding(location="shared.py:1"), scope="whole")
    commit_on_main(repo, {"shared.py": "shared = 2\n", "target.py": "target = 1\n"})
    run_test_git(repo, "merge", "-q", "--no-edit", "main")
    commit(repo, {"slice.py": _CHANGED})

    result, reviewer = await _difference(repo, first)

    assert _shown(repo, reviewer) == ["slice.py"]
    # The target's change to shared.py is not taken for the slice's fix of the finding there.
    assert judge.await_args is not None
    assert judge.await_args.kwargs["diff"].changed_paths == {"slice.py"}
    assert (result.verdict, _titles(result)) == ("FAIL", ["the first defect"])


@pytest.mark.asyncio
async def test_after_a_catch_up_alone_nothing_is_reviewed(repo: Path) -> None:
    first = await _first_review(repo)
    commit_on_main(repo, {"shared.py": "shared = 2\n"})
    run_test_git(repo, "merge", "-q", "--no-edit", "main")

    result, _ = await _difference(repo, first)

    assert SKIPPED_KEY in result.outputs


# --- earlier findings ---------------------------------------------------------------------


@pytest.mark.asyncio
async def test_open_findings_are_told_and_carried(repo: Path, judge: AsyncMock) -> None:
    first = await _first_review(repo, _finding())
    commit(repo, {"new.py": "new = 1\n"})

    result, reviewer = await _difference(repo, first, _finding("a new defect", "new.py:1"))

    assert "the first defect" in _sent(reviewer)[EARLIER_FINDINGS_INPUT]
    assert _titles(result) == ["the first defect", "a new defect"]
    assert result.verdict == "FAIL"


@pytest.mark.asyncio
async def test_accepted_findings_are_closed(repo: Path, judge: AsyncMock) -> None:
    first = await _first_review(repo, _finding())
    stamp_pm_acceptance(first, str(repo), today=date(2026, 1, 3))
    commit(repo, {"new.py": "new = 1\n"})

    result, reviewer = await _difference(repo, first)

    assert "the first defect" not in _sent(reviewer)[EARLIER_FINDINGS_INPUT]
    assert (result.verdict, _titles(result)) == ("PASS", [])
    judge.assert_not_awaited()
    assert first.findings  # the run's own record keeps them
    assert read_saved_review(repo / REVIEW_PATH)["pm_accepted"] is None


# --- when the difference is not known, the whole slice ------------------------------------


async def _assert_whole_review(
    repo: Path, earlier: ActionResult | None, caplog: pytest.LogCaptureFixture, why: str
) -> None:
    caplog.clear()
    with caplog.at_level(logging.WARNING, logger=_ROUNDS):
        result, reviewer = await _difference(repo, earlier)

    assert result.success, result.error
    assert EARLIER_FINDINGS_INPUT not in _sent(reviewer)
    assert _sent(reviewer)["diff"].endswith(BRANCH)
    assert "slice.py" in _shown(repo, reviewer)
    assert result.metadata[REVIEWED_TREE_KEY] == tree(repo)
    warnings = [r for r in caplog.records if r.name == _ROUNDS and r.levelname == "WARNING"]
    assert [why in r.getMessage() for r in warnings] == [True]


@pytest.mark.asyncio
async def test_without_a_review_file(repo: Path, caplog: pytest.LogCaptureFixture) -> None:
    await _assert_whole_review(repo, None, caplog, "is not an existing file")


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("reviewed_tree", "why"),
    [(None, "names no reviewed tree"), (MISSING_TREE, "git cannot compare the reviewed tree")],
)
async def test_without_a_usable_tree_in_the_file(
    repo: Path, caplog: pytest.LogCaptureFixture, reviewed_tree: str | None, why: str
) -> None:
    write_review(repo, reviewed_tree=reviewed_tree)
    commit(repo, {})
    await _assert_whole_review(repo, None, caplog, why)


@pytest.mark.asyncio
async def test_after_a_provider_failure(repo: Path, caplog: pytest.LogCaptureFixture) -> None:
    await _first_review(repo)
    path = repo / REVIEW_PATH
    text = path.read_text(encoding="utf-8")
    kept = [line for line in text.splitlines() if not line.startswith("reviewedTree:")]
    path.write_text("\n".join(kept).replace("---\n", "---\nproviderFailure: true\n", 1), "utf-8")
    commit(repo, {"slice.py": _CHANGED})
    assert read_saved_review(path)["provider_failure"]

    await _assert_whole_review(repo, None, caplog, "names no reviewed tree")


@pytest.mark.asyncio
@pytest.mark.parametrize("in_run", ["another-tree", "another-template", "nothing"])
async def test_without_the_files_review_in_the_run(
    repo: Path, caplog: pytest.LogCaptureFixture, in_run: str
) -> None:
    first = await _first_review(repo)
    commit(repo, {"slice.py": _CHANGED})
    if in_run == "another-tree":
        first.metadata[REVIEWED_TREE_KEY] = tree(repo, "main")
    else:
        first.metadata["template"] = "tasks"
    earlier = None if in_run == "nothing" else first

    await _assert_whole_review(repo, earlier, caplog, "this run has no 'code' review")


@pytest.mark.asyncio
@pytest.mark.parametrize("name", ["pyproject.toml", "slice.py"])
async def test_a_whole_review_shows_the_hidden_files_only_when_one_changed(
    repo: Path, name: str
) -> None:
    commit(repo, {"settings.yaml": "a: 1\n"})
    await _first_review(repo)
    commit(repo, {name: "changed = 1\n"})

    result, reviewer = await _difference(repo, None)

    hidden = ["pyproject.toml", "settings.yaml"] if name == "pyproject.toml" else []
    assert [path for path in _shown(repo, reviewer) if not path.endswith(".py")] == hidden
    assert result.metadata[REVIEWED_TREE_KEY] == tree(repo)


@pytest.mark.asyncio
@pytest.mark.parametrize("scope", ["changes", "whole"])
async def test_a_new_run_shows_the_hidden_files_that_changed(repo: Path, scope: str) -> None:
    await _first_review(repo)
    commit(repo, {"pyproject.toml": "changed = 1\n"})

    _, reviewer = await _difference(repo, None, round_scope=scope)

    assert "pyproject.toml" in _shown(repo, reviewer)


@pytest.mark.asyncio
async def test_a_first_review_leaves_the_hidden_files_out(repo: Path) -> None:
    commit(repo, {"pyproject.toml": "a = 1\n"})

    _, reviewer = await _difference(repo, None)

    assert "pyproject.toml" not in _shown(repo, reviewer)


@pytest.mark.asyncio
async def test_after_a_review_with_no_usable_verdict(
    repo: Path, caplog: pytest.LogCaptureFixture
) -> None:
    commit(repo, {"pyproject.toml": "a = 1\n"})
    write_review(repo, reviewed_tree=tree(repo), verdict=Verdict.UNKNOWN)
    commit(repo, {})

    await _assert_whole_review(repo, None, caplog, "has no usable verdict")


@pytest.mark.asyncio
async def test_an_accepted_review_with_no_usable_verdict_stands(repo: Path) -> None:
    write_review(repo, reviewed_tree=tree(repo), verdict=Verdict.UNKNOWN, pm_accepted="20260103")
    commit(repo, {})

    result, _ = await _difference(repo, None)

    assert SKIPPED_KEY in result.outputs


@pytest.mark.asyncio
async def test_when_git_cannot_build_the_base(
    repo: Path, caplog: pytest.LogCaptureFixture, monkeypatch: pytest.MonkeyPatch
) -> None:
    first = await _first_review(repo)
    commit(repo, {"slice.py": _CHANGED})
    monkeypatch.setattr(
        "squadron.pipeline.actions.review_unreviewed.difference_base_tree", lambda *_args: None
    )
    await _assert_whole_review(repo, first, caplog, "the base of the difference cannot be built")


@pytest.mark.asyncio
async def test_the_next_round_can_follow_a_difference_review(repo: Path) -> None:
    first = await _first_review(repo)
    commit(repo, {"slice.py": _CHANGED})
    second, _ = await _difference(repo, first)
    commit(repo, {"other.py": "other = 1\n"})

    third, reviewer = await _difference(repo, second)

    assert third.success and _shown(repo, reviewer) == ["other.py"]
    assert RANGE_END_KEY in second.metadata


# --- refusals -----------------------------------------------------------------------------


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("params", "why"),
    [
        ({"diff": "HEAD~1"}, "remove diff"),
        ({"slice": None, "diff": "HEAD~1"}, "resolved none"),
        ({"slice": None}, "needs a diff"),
    ],
)
async def test_a_review_of_something_else_is_refused(
    repo: Path, params: dict[str, object], why: str
) -> None:
    result, reviewer = await _difference(repo, None, **params)

    assert not result.success
    assert result.error is not None and why in result.error
    reviewer.assert_not_awaited()


def test_a_template_other_than_code_is_refused(repo: Path) -> None:
    load_all_templates()
    document, code = get_template("slice"), get_template("code")
    assert document is not None and code is not None

    with pytest.raises(RoundScopeError, match="'round_scope: unreviewed' is for a review of a diff"):
        require_diff(RoundScope.UNREVIEWED, document, [{"input": "a.md"}], "review")
    with pytest.raises(RoundScopeError, match="is for the 'code' template, not 'my-code'"):
        plan_unreviewed(
            slice_review_context(repo), dataclasses.replace(code, name="my-code"), SLICE_INFO, "main..x"
        )
