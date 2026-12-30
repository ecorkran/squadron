"""Fixtures for the later-round tests: a repository with an earlier review's range end (954)."""

from __future__ import annotations

import subprocess
from pathlib import Path
from unittest.mock import MagicMock

from squadron.pipeline.actions import ActionType
from squadron.pipeline.actions.review_rounds import RoundPlan
from squadron.pipeline.models import ActionContext, ActionResult
from squadron.pipeline.usage_capture import UsageCapture
from tests.recipes.support import defect_repo

#: Three commits back: the base the slice's whole range starts at.
WHOLE_RANGE = "HEAD~3..HEAD"


def git(repo: Path, *args: str) -> str:
    done = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, check=True)
    return done.stdout.strip()


def later_round_repo(root: Path) -> Path:
    """Base, the defect commit, an ``other.py`` commit (the earlier range end), a revise commit."""
    repo = defect_repo(root)
    (repo / "src" / "other.py").write_text("x = 1\n", encoding="utf-8")
    git(repo, "add", ".")
    git(repo, "commit", "-qm", "other")
    (repo / "src" / "app.py").write_text("def add(a, b):\n    return a + b + 0\n", encoding="utf-8")
    git(repo, "commit", "-qam", "revise")
    return repo


def earlier_finding(finding_id: str, location: str, severity: str = "concern") -> dict[str, object]:
    """An earlier review's finding dict, as ``StructuredFinding.__dict__`` gives it."""
    return {
        "id": finding_id,
        "severity": severity,
        "category": "correctness",
        "summary": f"summary of {finding_id}",
        "description": f"description of {finding_id}",
        "location": location,
        "location_verified": True,
        "raw_category": None,
        "conflicts_with": None,
        "carried_from": None,
    }


def round_plan(
    repo: Path, earlier_findings: list[dict[str, object]], earlier_end: str | None = None
) -> RoundPlan:
    """A later round whose earlier review ended at ``earlier_end``, by default ``HEAD~1``."""
    earlier_end = earlier_end or git(repo, "rev-parse", "HEAD~1")
    this_end = git(repo, "rev-parse", "HEAD")
    earlier = ActionResult(
        success=True, action_type=ActionType.REVIEW, outputs={}, findings=list(earlier_findings)
    )
    return RoundPlan(
        whole_range=WHOLE_RANGE,
        earlier=earlier,
        earlier_end=earlier_end,
        this_end=this_end,
        round_range=f"{earlier_end}..{this_end}",
    )


def round_context(repo: Path, iteration: int = 1) -> ActionContext:
    return ActionContext(
        pipeline_name="p",
        run_id="run-1",
        params={"template": "code", "diff": WHOLE_RANGE},
        step_name="review",
        step_index=0,
        prior_outputs={},
        resolver=MagicMock(),
        cf_client=MagicMock(),
        cwd=str(repo),
        iteration=iteration,
        usage_capture=UsageCapture(set()),
    )
