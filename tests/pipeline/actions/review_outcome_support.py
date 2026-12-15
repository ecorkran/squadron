"""Builders for the review outcome tests (slice 955)."""

from __future__ import annotations

import subprocess
from pathlib import Path
from unittest.mock import MagicMock

from squadron.metrology.review_outcome_models import OutcomeStore
from squadron.pipeline.actions import ActionType
from squadron.pipeline.actions.review_outputs import FINDING_INPUT_FILE, ReviewOutputKey
from squadron.pipeline.models import ActionContext, ActionResult
from squadron.pipeline.resolver import ModelResolver
from squadron.pipeline.usage_capture import UsageCapture

REVIEW_FILE = "project-documents/user/reviews/1-review.code.x.md"


def git(root: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)


def project_repo(root: Path) -> Path:
    """A git repository with a remote, so it has a project identity, and one commit."""
    git(root, "init", "-b", "main")
    git(root, "config", "user.email", "t@example.com")
    git(root, "config", "user.name", "t")
    git(root, "remote", "add", "origin", "https://example.com/a/b.git")
    (root / "app.py").write_text("x = 1\n", encoding="utf-8")
    git(root, "add", ".")
    git(root, "commit", "-m", "init")
    return root


def finding(
    severity: str = "concern",
    number: int = 1,
    location: str | None = "app.py:1",
    input_file: str | None = None,
    **extra: object,
) -> dict[str, object]:
    made: dict[str, object] = {
        "id": f"F{number:03d}",
        "severity": severity,
        "category": "bug",
        "summary": f"finding {number}",
        "location": location,
        **extra,
    }
    if input_file is not None:
        made[FINDING_INPUT_FILE] = input_file
    return made


def review_of(
    *findings: dict[str, object],
    input_files: list[str] | None = None,
    review_file: str | None = REVIEW_FILE,
) -> ActionResult:
    outputs: dict[str, object] = {ReviewOutputKey.RESPONSE: "raw"}
    if input_files is not None:
        outputs[ReviewOutputKey.INPUT_FILES] = input_files
    if review_file is not None:
        outputs[ReviewOutputKey.REVIEW_FILE] = review_file
    return ActionResult(
        success=True,
        action_type=ActionType.REVIEW,
        outputs=outputs,
        verdict="CONCERNS",
        findings=list(findings),
        metadata={"template": "code"},
    )


def action_context(
    root: Path, store: OutcomeStore | None, *, iteration: int = 0, **params: object
) -> ActionContext:
    return ActionContext(
        pipeline_name="p6",
        run_id="run-1",
        params=dict(params),
        step_name="review",
        step_index=0,
        prior_outputs={},
        resolver=ModelResolver(),
        cf_client=MagicMock(),
        cwd=str(root),
        iteration=iteration,
        usage_capture=UsageCapture(set()),
        outcome_store=store,
    )
