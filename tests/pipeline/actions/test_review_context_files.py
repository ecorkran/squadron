"""The review action records the parent documents of what it reviewed (slice 268 D6)."""

from __future__ import annotations

import subprocess
from collections.abc import Iterator
from pathlib import Path
from unittest.mock import patch

import pytest

from squadron.pipeline.actions.review import ReviewAction
from squadron.pipeline.actions.review_outputs import (
    ReviewOutputKey,
    build_context_files,
    review_context_files,
)
from squadron.pipeline.models import ActionResult
from squadron.review.persistence import TASKS_DIR, SliceInfo
from tests.pipeline.actions.test_review_action_parts import context, review_result

_P = "squadron.pipeline.actions.review"
_DESIGN = "project-documents/user/slices/194-slice.loop-step-type.md"
_ARCH = "project-documents/user/architecture/100-arch.md"
_PLAN = "project-documents/user/architecture/100-slices.md"
_TASKS_NAME = "194-tasks.loop-step-type.md"
_TASKS = str(TASKS_DIR / _TASKS_NAME)


def _slice_info(*, arch_file: str = _ARCH, slice_plan_file: str | None = _PLAN) -> SliceInfo:
    info = SliceInfo(
        index=194,
        name="loop-step-type",
        slice_name="loop-step-type",
        design_file=_DESIGN,
        task_files=[_TASKS_NAME],
        arch_file=arch_file,
        project="squadron",
    )
    if slice_plan_file is not None:
        info["slice_plan_file"] = slice_plan_file
    return info


@pytest.fixture
def project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    monkeypatch.chdir(tmp_path)
    for doc in (_DESIGN, _ARCH, _PLAN, _TASKS):
        (tmp_path / doc).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / doc).write_text("# doc\n")
    with patch("squadron.review.persistence.resolve_reviewed_sha", return_value="abc123"):
        yield tmp_path


async def _run(project: Path, **params: object) -> ActionResult:
    with (
        patch(f"{_P}.resolve_slice_info", return_value=_slice_info()),
        patch(f"{_P}.run_review_with_profile", return_value=review_result()),
    ):
        result = await ReviewAction().execute(context(project, **params))
    assert result.success is True, result.error
    return result


@pytest.mark.parametrize(
    ("template", "expected"),
    [
        ("slice", [_ARCH, _PLAN]),
        ("judge.slice-vs-arch", [_ARCH, _PLAN]),
        ("tasks", [_DESIGN, _ARCH, _PLAN]),
    ],
)
@pytest.mark.asyncio
async def test_slice_resolved_review_records_its_parents(
    project: Path, template: str, expected: list[str]
) -> None:
    result = await _run(project, template=template)

    assert review_context_files(result) == expected


@pytest.mark.asyncio
async def test_review_of_an_explicit_input_records_none(project: Path) -> None:
    result = await _run(project, template="slice", input=_DESIGN, against=_ARCH)

    assert ReviewOutputKey.CONTEXT_FILES not in result.outputs


def _git(project: Path, *args: str) -> None:
    identity = ["-c", "user.name=t", "-c", "user.email=t@example.invalid"]
    subprocess.run(["git", *identity, *args], cwd=project, check=True, capture_output=True)


@pytest.mark.asyncio
async def test_code_review_records_none(project: Path) -> None:
    _git(project, "init", "-q", "-b", "main")
    _git(project, "commit", "-q", "--allow-empty", "-m", "base")
    _git(project, "checkout", "-q", "-b", "work")
    (project / "app.py").write_text("x = 1\n")
    _git(project, "add", "app.py")
    _git(project, "commit", "-q", "-m", "work")

    result = await _run(project, template="code", diff="main...HEAD")

    assert ReviewOutputKey.CONTEXT_FILES not in result.outputs


@pytest.mark.parametrize(
    ("against", "info", "expected"),
    [
        (_ARCH, _slice_info(), [_ARCH, _PLAN]),
        (_DESIGN, _slice_info(arch_file=""), [_DESIGN, _PLAN]),
        (_DESIGN, _slice_info(slice_plan_file=None), [_DESIGN, _ARCH]),
        (None, _slice_info(), [_ARCH, _PLAN]),
    ],
    ids=["against-is-arch", "no-arch", "no-slice-plan", "no-against"],
)
def test_build_context_files(against: str | None, info: SliceInfo, expected: list[str]) -> None:
    assert build_context_files(against, info) == expected


def test_reader_returns_none_without_the_key() -> None:
    assert review_context_files(ActionResult(success=True, action_type="review", outputs={})) is None


def test_reader_rejects_a_non_list_value() -> None:
    result = ActionResult(
        success=True, action_type="review", outputs={ReviewOutputKey.CONTEXT_FILES: _ARCH}
    )

    with pytest.raises(TypeError, match="context_files"):
        review_context_files(result)
