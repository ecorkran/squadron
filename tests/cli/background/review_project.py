"""What the reviews of a ``Scratch`` project look at, and what the model answers (slice 484)."""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import cast

from squadron.recipes.recipe_search import PROJECT_RECIPES_DIR
from squadron.review.persistence import REVIEWS_DIR, TASKS_DIR
from squadron.review.reviews_dir import unnamed_reviews_dir
from tests.cli.background.support import ALIAS, OTHER_ALIAS, Scratch
from tests.conftest import run_test_git
from tests.review.task_gate_support import CLEAN_BODY, OFFENDING_BODY

INITIATIVE = 300
#: Has a branch with one commit, and one clean task file.
SLICE = 310
#: Its task file merges the slice, so the gate fails it without a model.
GATED_SLICE = 311
#: Has two task files.
SPLIT_SLICE = 312
#: Planned only: it has neither a design nor a task file.
PLANNED_SLICE = 313
SLICE_NAME = "example"
SLICE_BRANCH = f"{SLICE}-slice.{SLICE_NAME}"
RECIPE = "pair"  # two reviewers, one on each alias

ARCH_FILE = f"project-documents/user/architecture/{INITIATIVE}-arch.example.md"
RULES_FILE = "extra-rules.md"
_TASK_FILES = {
    SLICE: {f"{SLICE}-tasks.{SLICE_NAME}.md": CLEAN_BODY},
    GATED_SLICE: {f"{GATED_SLICE}-tasks.{SLICE_NAME}.md": OFFENDING_BODY},
    SPLIT_SLICE: {f"{SPLIT_SLICE}-tasks.{SLICE_NAME}-{part}.md": CLEAN_BODY for part in (1, 2)},
}


def design_file(index: int) -> str:
    return f"project-documents/user/slices/{index}-slice.{SLICE_NAME}.md"


def task_files(index: int) -> list[str]:
    """The project-relative paths of the task files of slice *index*."""
    return [f"{TASKS_DIR}/{name}" for name in _TASK_FILES[index]]


def write_review_project(scratch: Scratch) -> None:
    """Add the documents, a recipe and the slice branch to the project, and tell ``cf``."""
    project = scratch.project
    _write(project / ARCH_FILE, "# Architecture\n\nOne module.\n")
    plan = project / f"project-documents/user/architecture/{INITIATIVE}-slices.example.md"
    _write(plan, "# Slices\n")
    for index, files in _TASK_FILES.items():
        _write(project / design_file(index), f"# Slice {index}\n\nAdd a function.\n")
        for name, body in files.items():
            _write(project / TASKS_DIR / name, body)
    (project / REVIEWS_DIR).mkdir(parents=True, exist_ok=True)
    _write(project / RULES_FILE, "Name things well.\n")
    _write(
        project / PROJECT_RECIPES_DIR / f"{RECIPE}.yaml",
        f"name: {RECIPE}\nreviewers: [{ALIAS}, {OTHER_ALIAS}]\n",
    )
    run_test_git(project, "add", "-A")
    run_test_git(project, "commit", "-q", "-m", "documents")
    run_test_git(project, "checkout", "-q", "-b", SLICE_BRANCH)
    _write(project / "src" / "app.py", "def added() -> int:\n    return 1\n")
    run_test_git(project, "add", "-A")
    run_test_git(project, "commit", "-q", "-m", "add a function")
    run_test_git(project, "checkout", "-q", "main")
    _describe(scratch)


def _describe(scratch: Scratch) -> None:
    def entry(index: int) -> dict[str, object]:
        design = None if index == PLANNED_SLICE else design_file(index)
        described = {"index": index, "name": f"Example {index}", "retroactive": False}
        return described | {"designFile": design, "status": "in_progress"}

    scratch.cf.describe(
        {
            "name": "scratch",
            "developmentPhase": "6",
            "fileArch": f"{INITIATIVE}-arch.example",
            "fileSlicePlan": f"{INITIATIVE}-slices.example",
            "fileSlice": SLICE_BRANCH,
        },
        slices=[entry(index) for index in (*_TASK_FILES, PLANNED_SLICE)],
        tasks=[
            {"index": index, "files": list(files), "completed": 0, "total": 1}
            for index, files in _TASK_FILES.items()
        ],
    )


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


@dataclass(frozen=True)
class Finding:
    severity: str  # FAIL, CONCERN, NOTE or PASS
    title: str
    location: str = "src/app.py:1"

    def text(self) -> str:
        return (
            f"### [{self.severity}] {self.title}\n"
            f"category: correctness\nlocation: {self.location}\nBecause of {self.title}.\n"
        )


def answer(verdict: str, *findings: Finding) -> str:
    """A model's review with *verdict*, in the format the templates ask for."""
    listed = "\n".join(finding.text() for finding in findings)
    return f"## Summary\n{verdict}\n\n## Findings\n\n{listed}"


PASSING = answer("PASS", Finding("PASS", "all is well"))
FAILING = answer("FAIL", Finding("FAIL", "wrong result"))


def saved_reviews(project: Path) -> list[str]:
    """The names of the review files in the project's reviews directory."""
    return sorted(path.name for path in (project / REVIEWS_DIR).iterdir() if path.is_file())


def unnamed_file(receipt: Mapping[str, object]) -> Path:
    """Where the background review of *receipt* is saved when it has no name."""
    return unnamed_reviews_dir() / f"{receipt['run_id']}.md"


#: What two reviews of one thing differ in: dates and durations.
_TIMES = re.compile(r"(dateCreated|dateUpdated|[Dd]uration\w*): .*")


def without_times(path: Path) -> str:
    return _TIMES.sub("*", path.read_text())


def start_review(scratch: Scratch, *arguments: str, model: str = ALIAS) -> dict[str, object]:
    """The receipt of ``sq review *arguments --background``, on the stub model by default."""
    result = scratch.run_sq("review", *arguments, "--background", "--model", model)
    assert (result.code, result.stderr) == (0, ""), result.stdout + result.stderr
    return result.document


def refused_review(scratch: Scratch, *arguments: str, model: str = ALIAS) -> dict[str, object]:
    """The start document of a review that must not start. It leaves no record and no log."""
    before = _records(scratch)
    result = scratch.run_sq("review", *arguments, "--background", "--model", model)
    assert (result.code, result.stderr) == (1, ""), result.stdout + result.stderr
    document = result.document
    assert [document[key] for key in ("started", "run_id", "log_path", "pid")] == [
        False,
        None,
        None,
        None,
    ]
    assert _records(scratch) == before
    return document


def failure_of(document: dict[str, object]) -> dict[str, object]:
    failure = document["failure"]
    assert isinstance(failure, dict)
    return cast("dict[str, object]", failure)


def _records(scratch: Scratch) -> set[str]:
    """The records and logs of the reviews."""
    return {path.name for path in scratch.reviews.records_dir.glob("review-*")}
