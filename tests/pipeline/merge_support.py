"""A slice repository for the tests of what a merge needs (slice 204).

``slice_repo`` leaves the slice branch checked out with a design, a checked task file and
code, one commit ahead of ``main``.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Sequence
from datetime import datetime
from pathlib import Path
from unittest.mock import MagicMock

from squadron.config.keys import CHECKS_COMMANDS_KEY
from squadron.config.manager import PROJECT_CONFIG_FILE
from squadron.documents.frontmatter import update_frontmatter
from squadron.integrations.context_forge import ProjectInfo, SliceEntry, TaskEntry
from squadron.pipeline.actions.review_outputs import ReviewOutputKey
from squadron.pipeline.checks import ChecksRecord, ChecksStatus, CommandResult, write_record
from squadron.pipeline.models import ActionResult
from squadron.review.models import ReviewFinding, ReviewResult, Verdict
from squadron.review.persistence import (
    REVIEWS_DIR,
    TASKS_DIR,
    SliceInfo,
    resolve_slice_info,
    save_review_result,
)
from squadron.review.saved_review import PM_ACCEPTED_KEY
from tests.conftest import run_test_git

SLICE = 105
SLICE_NAME = "batch-foo"
BRANCH = f"{SLICE}-slice.{SLICE_NAME}"
DESIGN_FILE = f"project-documents/user/slices/{SLICE}-slice.{SLICE_NAME}.md"
TASK_FILE = f"{SLICE}-tasks.{SLICE_NAME}.md"
TASK_PATH = str(TASKS_DIR / TASK_FILE)
REVIEW_PATH = str(REVIEWS_DIR / f"{SLICE}-review.code.{SLICE_NAME}.md")
#: A tree no repository has.
MISSING_TREE = "1" * 40

SLICE_INFO = SliceInfo(
    index=SLICE,
    name="Batch Foo",
    slice_name=SLICE_NAME,
    design_file=DESIGN_FILE,
    task_files=[TASK_FILE],
    arch_file="a.md",
    project="squadron",
)


def cf_client() -> MagicMock:
    """Context Forge knowing the one slice, with no integration branch set."""
    client = MagicMock()
    client.list_slices.return_value = [
        SliceEntry(
            index=SLICE,
            name="Batch Foo",
            design_file=DESIGN_FILE,
            status="in_progress",
            retroactive=False,
        )
    ]
    client.list_tasks.return_value = [TaskEntry(index=SLICE, files=[TASK_FILE])]
    client.get_project.return_value = ProjectInfo(
        arch_file="a.md", slice_plan="p", phase="Phase 6", slice=str(SLICE), name="squadron"
    )
    client.get_config.return_value = ""
    client.list_worktrees.return_value = []
    return client


def write(repo: Path, files: dict[str, str | None]) -> None:
    """Write each file; ``None`` deletes it."""
    for name, text in files.items():
        path = repo / name
        if text is None:
            path.unlink()
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def commit(repo: Path, files: dict[str, str | None], message: str = "change") -> str:
    """Commit ``files``, and whatever else is uncommitted; returns the commit's tree."""
    write(repo, files)
    run_test_git(repo, "add", "-A")
    run_test_git(repo, "commit", "-q", "-m", message)
    return tree(repo)


def commit_on_main(repo: Path, files: dict[str, str | None], message: str = "target work") -> None:
    """Move the target on, and return to the slice branch."""
    run_test_git(repo, "checkout", "-q", "main")
    commit(repo, files, message)
    run_test_git(repo, "checkout", "-q", BRANCH)


def tree(repo: Path, ref: str = "HEAD") -> str:
    return run_test_git(repo, "rev-parse", f"{ref}^{{tree}}").strip()


def current_branch(repo: Path) -> str:
    return run_test_git(repo, "branch", "--show-current").strip()


def subjects(repo: Path, ref: str) -> list[str]:
    return run_test_git(repo, "log", ref, "--format=%s").splitlines()


def slice_repo(repo: Path) -> Path:
    """Give ``repo`` (a repository on ``main``) shared code and the slice's branch, checked out."""
    commit(repo, {"shared.py": "shared = 1\n", "pyproject.toml": "[project]\nname = 'demo'\n"})
    run_test_git(repo, "checkout", "-q", "-b", BRANCH)
    commit(
        repo,
        {
            DESIGN_FILE: "---\ndocType: slice-design\nstatus: in_progress\n---\n# Design\n",
            TASK_PATH: "---\ndocType: tasks\nstatus: in_progress\n---\n- [x] Task 1\n",
            "slice.py": "one = 1\ntwo = 2\nthree = 3\n",
        },
        "slice work",
    )
    return repo


def write_review(
    repo: Path,
    verdict: Verdict = Verdict.PASS,
    *,
    reviewed_tree: str | None,
    pm_accepted: str | None = None,
    findings: Sequence[ReviewFinding] = (),
    slice_info: SliceInfo = SLICE_INFO,
) -> Path:
    """Save a slice's code review as squadron writes it, uncommitted."""
    result = ReviewResult(
        verdict=verdict,
        findings=list(findings),
        raw_output="the raw review",
        template_name="code",
        input_files={},
        timestamp=datetime(2026, 1, 2),
        model="some-model",
    )
    path = save_review_result(
        result, "code", slice_info, reviews_dir=repo / REVIEWS_DIR, reviewed_tree=reviewed_tree
    )
    if pm_accepted is not None:
        update_frontmatter(path, {PM_ACCEPTED_KEY: int(pm_accepted)}, today=pm_accepted)
    return path


def scripted_review(repo: Path, index: int, client: MagicMock, verdict: str) -> ActionResult:
    """A code review of the committed code, for a fake review action: its file and its result."""
    info = resolve_slice_info(client, index)
    path = write_review(repo, Verdict(verdict), reviewed_tree=tree(repo), slice_info=info)
    outputs: dict[str, object] = {ReviewOutputKey.REVIEW_FILE: str(path.relative_to(repo))}
    return ActionResult(success=True, action_type="review", outputs=outputs, verdict=verdict)


def python_check(code: str) -> str:
    """A check command that runs *code*; it must hold no double quote."""
    return f'{sys.executable} -c "{code}"'


def configure_checks(repo: Path, *commands: str) -> None:
    """Set the project's check commands, uncommitted."""
    write(repo, {PROJECT_CONFIG_FILE: f"{json.dumps(CHECKS_COMMANDS_KEY)} = {json.dumps(commands)}\n"})


def write_checks(repo: Path, *commands: str, tree_id: str | None = None, exit_code: int = 0) -> None:
    """Record that ``commands`` ran on ``tree_id``, by default the tip's tree."""
    results = [
        CommandResult(command=c, exit_code=exit_code, started=True, error=None, output_tail="")
        for c in commands
    ]
    failed = commands and exit_code != 0
    record = ChecksRecord(
        status=ChecksStatus.FAILED if failed else ChecksStatus.PASSED,
        tree=tree_id or tree(repo),
        commands=results,
        created_files=[],
    )
    write_record(record, str(repo))
