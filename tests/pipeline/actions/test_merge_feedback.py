"""What a ``feedback: merge`` dispatch asks for, and when it is skipped (slice 204 D6)."""

from __future__ import annotations

import asyncio
import dataclasses
import json
import logging
from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest

from squadron.pipeline.actions import ActionType
from squadron.pipeline.actions.checks import COMMANDS_OUTPUT, CREATED_FILES_OUTPUT
from squadron.pipeline.actions.dispatch import DispatchAction
from squadron.pipeline.actions.merge_feedback import (
    BINDING_DOCUMENTS,
    NOTHING_TO_FIX,
    merge_prompt,
)
from squadron.pipeline.actions.review_outputs import ReviewOutputKey
from squadron.pipeline.checks import CommandResult
from squadron.pipeline.dispatch_keys import FEEDBACK_KEY
from squadron.pipeline.merge_gate import GATE_PROBLEMS_OUTPUT, GateProblemKind
from squadron.pipeline.models import SKIPPED_KEY, ActionContext, ActionResult
from squadron.review.models import Verdict
from tests.pipeline.actions.dispatch_helpers import (
    DISPATCH_MODULE,
    make_agent_mock,
    make_context,
    make_registry,
    openrouter_profile,
)
from tests.pipeline.merge_support import MISSING_TREE, write_review

PASSED = CommandResult(command="lint", exit_code=0, started=True, error=None, output_tail="fine")
FAILED = CommandResult(command="unit", exit_code=3, started=True, error=None, output_tail="1 broken")
TIMED_OUT = CommandResult(
    command="slow", exit_code=None, started=True, error="timed out after 5 s", output_tail=""
)
NOT_STARTED = CommandResult(
    command="gone", exit_code=None, started=False, error="could not start: no gone", output_tail=""
)
FINDING: dict[str, object] = {"severity": "fail", "summary": "Wrong sum", "location": "slice.py:2"}


def _checks(*commands: CommandResult, created: tuple[str, ...] = ()) -> ActionResult:
    return ActionResult(
        success=False,
        action_type=ActionType.CHECKS,
        outputs={
            COMMANDS_OUTPUT: [command.model_dump(mode="json") for command in commands],
            CREATED_FILES_OUTPUT: list(created),
        },
    )


def _review(
    *findings: dict[str, object], file: Path | None = None, verdict: str = "FAIL"
) -> ActionResult:
    outputs: dict[str, object] = {ReviewOutputKey.INPUT_FILE: "slice.py"}
    if file is not None:
        outputs[ReviewOutputKey.REVIEW_FILE] = str(file)
    return ActionResult(
        success=True,
        action_type=ActionType.REVIEW,
        outputs=outputs,
        verdict=verdict,
        findings=list(findings),
    )


def _refused(*kinds: GateProblemKind) -> ActionResult:
    return ActionResult(
        success=False,
        action_type=ActionType.BRANCH,
        outputs={GATE_PROBLEMS_OUTPUT: [kind.value for kind in kinds]},
    )


def _context(*earlier: ActionResult, cwd: str = ".", **params: object) -> ActionContext:
    return make_context(
        params={FEEDBACK_KEY: "merge", **params},
        prior_outputs={str(index): result for index, result in enumerate(earlier)},
        cwd=cwd,
    )


VERDICT_REFUSED = _refused(GateProblemKind.VERDICT)


class TestPrompt:
    def test_a_failed_command_with_its_output(self) -> None:
        prompt = merge_prompt(_context(_checks(PASSED, FAILED, TIMED_OUT)))

        assert prompt is not None
        assert prompt.startswith(BINDING_DOCUMENTS)
        assert "`unit` failed (exit code 3)" in prompt
        assert "1 broken" in prompt
        assert "`slow` failed (timed out after 5 s). No output." in prompt
        assert "`lint`" not in prompt

    def test_the_findings_of_a_refused_verdict(self) -> None:
        prompt = merge_prompt(_context(_review(FINDING), VERDICT_REFUSED))

        assert prompt is not None
        assert "[fail] Wrong sum (slice.py:2)" in prompt
        assert "in place" not in prompt
        assert "check commands" not in prompt

    def test_failed_commands_and_findings_together(self) -> None:
        refused = _refused(GateProblemKind.VERDICT, GateProblemKind.CHECKS)

        prompt = merge_prompt(_context(_checks(FAILED), _review(FINDING), refused))

        assert prompt is not None
        assert prompt.index("`unit` failed") < prompt.index("Wrong sum")

    def test_a_command_that_did_not_start_is_left_out_of_the_others(self) -> None:
        prompt = merge_prompt(_context(_checks(NOT_STARTED, FAILED)))

        assert prompt is not None
        assert "`gone`" not in prompt

    def test_a_created_file_is_named(self) -> None:
        prompt = merge_prompt(_context(_checks(PASSED, created=("report.py",))))

        assert prompt is not None
        assert "- `report.py`" in prompt
        assert ".gitignore" in prompt

    def test_only_the_latest_checks_count(self) -> None:
        assert merge_prompt(_context(_checks(FAILED), _checks(PASSED))) is None

    @pytest.mark.parametrize(
        "earlier",
        [
            pytest.param([], id="first round"),
            pytest.param([_checks(NOT_STARTED)], id="did not start"),
            # The checks failed because a command edited a tracked file: update commits it.
            pytest.param([_checks(PASSED)], id="edited a tracked file"),
            pytest.param(
                [_review(FINDING), _refused(GateProblemKind.CHECKS)], id="verdict not refused"
            ),
            pytest.param([_review(FINDING)], id="no merge yet"),
            pytest.param([_review(verdict="UNKNOWN"), VERDICT_REFUSED], id="provider failure"),
        ],
    )
    def test_nothing_to_fix(self, earlier: list[ActionResult]) -> None:
        assert merge_prompt(_context(*earlier)) is None

    def test_results_from_saved_run_state_give_the_same_prompt(self) -> None:
        earlier = [_checks(FAILED, created=("report.py",)), _review(FINDING), VERDICT_REFUSED]
        restored = [ActionResult(**json.loads(json.dumps(dataclasses.asdict(r)))) for r in earlier]

        prompt = merge_prompt(_context(*earlier))

        assert prompt is not None
        assert merge_prompt(_context(*restored)) == prompt


class TestAcceptedReview:
    def test_its_findings_are_not_sent(self, tmp_path: Path) -> None:
        file = write_review(tmp_path, Verdict.FAIL, reviewed_tree=MISSING_TREE, pm_accepted="20260103")
        review = _review(FINDING, file=file)

        assert merge_prompt(_context(review, VERDICT_REFUSED)) is None

        with_failure = merge_prompt(_context(_checks(FAILED), review, VERDICT_REFUSED))
        assert with_failure is not None
        assert "Wrong sum" not in with_failure

    def test_a_file_without_the_stamp(self, tmp_path: Path) -> None:
        file = write_review(tmp_path, Verdict.FAIL, reviewed_tree=MISSING_TREE)

        prompt = merge_prompt(_context(_review(FINDING, file=file), VERDICT_REFUSED))

        assert prompt is not None
        assert "Wrong sum" in prompt

    def test_a_file_that_is_gone_sends_the_findings(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        review = _review(FINDING, file=tmp_path / "gone.md")

        with caplog.at_level(logging.WARNING):
            prompt = merge_prompt(_context(review, VERDICT_REFUSED))

        assert prompt is not None
        assert "Wrong sum" in prompt
        [record] = caplog.records
        assert record.levelno == logging.WARNING
        assert record.name == "squadron.pipeline.actions.merge_feedback"
        assert "cannot tell whether the review was accepted" in record.getMessage()


class TestDispatch:
    def test_nothing_to_fix_skips_before_a_model_is_resolved(self) -> None:
        context = _context(prompt="Mind the tests.")

        result = asyncio.run(DispatchAction().execute(context))

        assert result.success
        assert result.outputs == {SKIPPED_KEY: NOTHING_TO_FIX}
        context.resolver.resolve_full.assert_not_called()  # type: ignore[attr-defined]

    def test_the_model_gets_the_steps_prompt_and_then_the_problems(self, tmp_path: Path) -> None:
        agent = make_agent_mock("Fixed.")
        delivered: list[str] = []
        handle = agent.handle_message

        def record(message: object) -> object:
            delivered.append(message.content)  # type: ignore[attr-defined]
            return handle(message)

        agent.handle_message = record
        context = _context(
            _review(FINDING), _checks(FAILED), cwd=str(tmp_path), prompt="Mind the tests."
        )
        with (
            patch(f"{DISPATCH_MODULE}.get_registry", return_value=make_registry(agent)),
            patch(f"{DISPATCH_MODULE}.get_profile", return_value=openrouter_profile()),
            patch(f"{DISPATCH_MODULE}.start_answer", new_callable=AsyncMock) as start_answer,
        ):
            asyncio.run(DispatchAction().execute(context))

        [prompt] = delivered
        assert prompt.index("Mind the tests.") < prompt.index(BINDING_DOCUMENTS)
        assert "`unit` failed" in prompt
        start_answer.assert_not_awaited()
