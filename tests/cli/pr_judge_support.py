"""Builders and fakes shared by the PR judge's CLI tests (slice 389). No model is called.

The ``judge_harness`` fixture that installs them lives in ``tests/cli/conftest.py``.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pytest

from squadron.cli.commands.review_pr import PrTarget
from squadron.codehost.models import PullRequestRecord
from squadron.core.models import Effort
from squadron.core.process_runner import ProcessResult
from squadron.models import aliases
from squadron.models.aliases import ModelAlias
from squadron.recipes.comb_call import StageModel
from squadron.review.default_reviewer import PR_JUDGE_MODEL
from squadron.review.models import (
    ReviewFinding,
    ReviewResult,
    Severity,
    StructuredFinding,
    Verdict,
)
from squadron.review.parsers import verdict_from_findings, verdict_from_severities
from squadron.review.persistence import save_review_result
from squadron.review.postable_review import PostableReview
from squadron.review.rules import RulesSource
from squadron.review.templates import ReviewTemplate
from tests.cli.pr_inline_support import finding
from tests.cli.pr_post_support import RECORD, Script, ok, stub_review_result
from tests.recipes.support import Scripted, ScriptedReviewCall, decisions_text, review_result

KEY_VARIABLE = "OPENROUTER_API_KEY"
JUDGE_ALIAS = "judge-ok"
#: ``--judge`` with the scripted judge.
JUDGE_OPTIONS = ("--judge", "--judge-model", JUDGE_ALIAS)
JUDGE_ALIASES: dict[str, ModelAlias] = {
    JUDGE_ALIAS: {
        "profile": "openrouter",
        "model": "vendor/judge",
        "effort": Effort.high,
        "max_output_tokens": 9000,
    },
    "judge-blind": {"profile": "openrouter", "model": "vendor/blind", "tool_use": False},
    "judge-lost": {"profile": "no-such-profile", "model": "vendor/lost"},
}

#: Each refusal of the judge's options (390 D3): the options, the key variable's value, and
#: what the message names.
REFUSED_JUDGES = [
    pytest.param(["--judge-model", JUDGE_ALIAS], "dummy", "requires --judge", id="without-judge"),
    pytest.param(
        ["--judge", "--judge-model", "sonnet-high-behavior"],
        "dummy",
        "needs a model alias, not 'sonnet-high-behavior', which is a recipe",
        id="recipe",
    ),
    pytest.param(
        ["--judge", "--judge-model", "no-such-alias"],
        "dummy",
        "needs a model alias, not 'no-such-alias'",
        id="unknown",
    ),
    pytest.param(["--judge", "--judge-model", ""], "dummy", "needs a model alias, not ''", id="empty"),
    pytest.param(
        ["--judge", "--judge-model", "judge-lost"],
        "dummy",
        "'no-such-profile' not found",
        id="no-profile",
    ),
    pytest.param(
        ["--judge", "--judge-model", "judge-blind"], "dummy", "has tool_use = false", id="no-tools"
    ),
    pytest.param(JUDGE_OPTIONS, "", f"needs {KEY_VARIABLE}", id="empty-key"),
]

JUDGE_MODEL = StageModel(
    alias="judge-1",
    model="vendor/judge",
    profile="openrouter",
    effort=None,
    max_output_tokens=None,
    allows_tools=True,
)

REVIEWED_SHA = "a" * 40

#: What the scripted ``git diff`` of the reviewed range prints.
CHANGE = """\
diff --git a/src/a.py b/src/a.py
--- a/src/a.py
+++ b/src/a.py
@@ -1 +1 @@
-value = 1
+value = 2
"""


def judged_diff(outcome: ProcessResult | Exception | None = None) -> Script:
    """The judge's own ``git diff``, for a scripted run that reaches the judge.

    It goes after ``resolve_script()``, whose ``--name-only`` entry must be used first.
    """
    return [(["git", "diff"], outcome if outcome is not None else ok(CHANGE))]


def judge_finding(
    finding_id: str, severity: str = "concern", category: str = "logic"
) -> StructuredFinding:
    return StructuredFinding(
        id=finding_id,
        severity=severity,
        category=category,
        summary=f"summary of {finding_id}",
        location="app.py:1",
        description=f"description of {finding_id}",
    )


def postable(
    *findings: StructuredFinding,
    complete: bool | None = True,
    verdict: Verdict = Verdict.CONCERNS,
    reviewed_sha: str = REVIEWED_SHA,
) -> PostableReview:
    return PostableReview(
        reviewed_sha=reviewed_sha,
        model="vendor/reviewer",
        verdict=verdict,
        findings=list(findings),
        total_findings=len(findings),
        complete=complete,
    )


def use_judge_aliases(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Test aliases, a dummy key, and no user config of this machine's."""
    monkeypatch.setattr(aliases, "load_user_aliases", lambda: dict(JUDGE_ALIASES))
    monkeypatch.setenv(KEY_VARIABLE, "dummy")
    user_file = tmp_path / "user-config.toml"
    monkeypatch.setattr("squadron.config.manager.user_config_path", lambda: user_file)


FAIL = finding("a fail", "src/a.py:1", Severity.FAIL)
CONCERN = finding("a false concern", "src/a.py:1")
NOTE = finding("a note", "src/a.py:1", Severity.NOTE)


@dataclass
class FakeReview:
    """Stands in for the review run, noting the directory each one was given."""

    findings: tuple[ReviewFinding, ...] = (FAIL, CONCERN, NOTE)
    cwds: list[str] = field(default_factory=list[str])

    def __call__(
        self, _type: str, inputs: dict[str, str], *_args: object, **_kwargs: object
    ) -> ReviewResult:
        self.cwds.append(inputs["cwd"])
        return stub_review_result(
            verdict=verdict_from_findings(list(self.findings)), findings=list(self.findings)
        )


class JudgeCall(ScriptedReviewCall):
    """The scripted judge call; ``on_call`` runs while the call is being made.

    It answers for ``JUDGE_ALIAS`` and for the default judge.
    """

    def __init__(self) -> None:
        super().__init__({JUDGE_ALIAS: [], PR_JUDGE_MODEL: []})
        self.kwargs: list[dict[str, Any]] = []
        self.on_call: Callable[[], None] = lambda: None

    async def __call__(
        self, template: ReviewTemplate, inputs: dict[str, str], **kwargs: Any
    ) -> ReviewResult:
        self.kwargs.append(kwargs)
        self.on_call()
        return await super().__call__(template, inputs, **kwargs)


@dataclass
class JudgeHarness:
    """The fake judge and the fake scratch worktree ``run_judge`` makes for it."""

    root: Path
    call: JudgeCall = field(default_factory=JudgeCall)
    created: list[Path] = field(default_factory=list[Path])
    removed: list[Path] = field(default_factory=list[Path])
    #: What each worktree was told about submodules.
    fetch_submodules: list[bool] = field(default_factory=list[bool])
    #: Raised on entering the worktree, to stand in for a failed ``git worktree add``.
    worktree_error: Exception | None = None

    def answers(self, *verdicts: str) -> None:
        """The judge's verdict on each finding sent, in order."""
        pairs = [(f"F{index}", verdict) for index, verdict in enumerate(verdicts, 1)]
        self.returns(review_result([], raw=decisions_text(*pairs), cost=0.04))

    def returns(self, outcome: Scripted) -> None:
        for alias in self.call.script:
            self.call.script[alias] = [outcome]

    def sent(self) -> str:
        """The findings text of the one judge call made."""
        (record,) = self.call.calls
        return record.inputs["findings"]

    def worktree(
        self,
        _runner: object,
        _record: object,
        _head_ref: str,
        run_id: str,
        _checkout_cwd: str,
        *,
        fetch_submodules: bool,
    ) -> FakeScratchWorktree:
        """Stands in for ``ScratchWorktree``'s constructor."""
        self.fetch_submodules.append(fetch_submodules)
        return FakeScratchWorktree(self, self.root / f"judge-{run_id}")


class FakeScratchWorktree:
    """A directory in place of a git worktree, recording its creation and removal."""

    def __init__(self, harness: JudgeHarness, path: Path) -> None:
        self._harness = harness
        self.path = path

    def __enter__(self) -> FakeScratchWorktree:
        if self._harness.worktree_error is not None:
            raise self._harness.worktree_error
        self.path.mkdir(parents=True)
        self._harness.created.append(self.path)
        return self

    def __exit__(self, *exc_info: object) -> None:
        self._harness.removed.append(self.path)


def save_judged_review(
    directory: Path,
    *findings: ReviewFinding,
    complete: bool | None = True,
    record: PullRequestRecord = RECORD,
) -> Path:
    """A saved review, written by the saver as ``--json`` writes it.

    ``complete=None`` leaves the key out, as a file saved before 389 does.
    """
    target = PrTarget(record, RulesSource.PROJECT, qualify=False)
    json_fields = target.json_fields()
    if complete is not None:
        json_fields["complete"] = complete
    verdict = verdict_from_severities(finding.severity for finding in findings)
    return save_review_result(
        stub_review_result(verdict=verdict, findings=list(findings)),
        "code",
        as_json=True,
        reviews_dir=directory,
        target=target,
        json_fields=json_fields,
    )
