"""Tests for prompt_renderer data models, builders, and render_step_instructions."""

from __future__ import annotations

import json
import logging
import shlex
from collections.abc import Callable
from dataclasses import asdict
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
import typer

from squadron.cli.commands import run as run_module
from squadron.core.models import Effort
from squadron.models.aliases import EffortRefusedError
from squadron.pipeline.actions import ActionType
from squadron.pipeline.dispatch_keys import DISPATCH_IO_KEYS
from squadron.pipeline.loop_commit import CommitScopeUnknownError
from squadron.pipeline.models import StepConfig
from squadron.pipeline.prompt_renderer import (
    ActionInstruction,
    CompletionResult,
    PromptOnlyUnsupportedError,
    StepInstructions,
    _render_branch,
    _render_cf_op,
    _render_checkpoint,
    _render_commit,
    _render_devlog,
    _render_dispatch,
    _render_review,
    _render_summary,
    render_loop_round_commit,
    render_step_instructions,
)
from squadron.pipeline.resolver import ModelResolver, ResolvedModel
from squadron.pipeline.step_effort import STEP_EFFORT_KEY
from squadron.pr.tasks import block_reasons_sentence
from tests.conftest import run_test_git

# ---------------------------------------------------------------------------
# T2: Data model tests
# ---------------------------------------------------------------------------


class TestActionInstruction:
    def test_round_trip_through_asdict_and_json(self) -> None:
        ai = ActionInstruction(
            action_type="cf-op",
            instruction="Set phase to 4",
            command="cf set phase 4",
        )
        d = asdict(ai)
        raw = json.dumps(d)
        restored = json.loads(raw)
        assert restored["action_type"] == "cf-op"
        assert restored["command"] == "cf set phase 4"

    def test_optional_fields_serialize_as_null(self) -> None:
        ai = ActionInstruction(action_type="dispatch", instruction="Do work")
        d = asdict(ai)
        assert d["command"] is None
        assert d["model"] is None
        assert d["model_switch"] is None
        assert d["template"] is None
        assert d["trigger"] is None
        assert d["resolved_instructions"] is None
        assert d["emit"] is None

    def test_all_fields_populated(self) -> None:
        ai = ActionInstruction(
            action_type="compact",
            instruction="Compact context",
            command="/compact [instructions]",
            model="sonnet",
            model_switch="/model sonnet",
            template="minimal",
            trigger=None,
            resolved_instructions="Keep slice design for 152",
        )
        d = asdict(ai)
        raw = json.dumps(d)
        restored = json.loads(raw)
        assert restored["resolved_instructions"] == "Keep slice design for 152"
        assert restored["template"] == "minimal"


class TestStepInstructions:
    def test_to_json_produces_valid_json(self) -> None:
        si = StepInstructions(
            run_id="run-20260403-slice-abc12345",
            step_name="design-0",
            step_type="design",
            step_index=0,
            total_steps=6,
            actions=[
                ActionInstruction(
                    action_type="cf-op",
                    instruction="Set phase to 4",
                    command="cf set phase 4",
                ),
            ],
        )
        raw = si.to_json()
        parsed = json.loads(raw)
        assert parsed["run_id"] == "run-20260403-slice-abc12345"
        assert parsed["step_name"] == "design-0"
        assert parsed["total_steps"] == 6
        assert len(parsed["actions"]) == 1
        assert parsed["actions"][0]["action_type"] == "cf-op"

    def test_empty_actions_list(self) -> None:
        si = StepInstructions(
            run_id="r1",
            step_name="s",
            step_type="t",
            step_index=0,
            total_steps=1,
            actions=[],
        )
        parsed = json.loads(si.to_json())
        assert parsed["actions"] == []


class TestCompletionResult:
    def test_serializes_correctly(self) -> None:
        cr = CompletionResult(
            status="completed",
            message="All steps complete",
            run_id="run-abc",
        )
        parsed = json.loads(cr.to_json())
        assert parsed["status"] == "completed"
        assert parsed["message"] == "All steps complete"
        assert parsed["run_id"] == "run-abc"


# ---------------------------------------------------------------------------
# T4: Action instruction builder tests
# ---------------------------------------------------------------------------


def _make_resolver(
    model_id: str = "resolved-model", profile: str | None = None, effort: Effort | None = None
) -> MagicMock:
    """A resolver whose ``resolve`` and ``resolve_full`` agree on one alias."""
    resolver = MagicMock()
    resolver.resolve.return_value = (model_id, profile)
    resolver.resolve_full.return_value = ResolvedModel(model_id, profile, effort=effort)
    return resolver


class TestRenderCfOp:
    def test_set_phase(self) -> None:
        result = _render_cf_op({"operation": "set_phase", "phase": 4}, {})
        assert result.action_type == ActionType.CF_OP
        assert result.command == "cf set phase 4"
        assert "4" in result.instruction

    def test_set_arch_resolves_via_plan_listing(self) -> None:
        result = _render_cf_op({"operation": "set_arch", "plan": "900"}, {})
        assert result.command == "cf list slices 900 --json"
        assert "cf set arch" in result.instruction
        assert "parent:" in result.instruction

    def test_build_context(self) -> None:
        result = _render_cf_op({"operation": "build_context"}, {})
        assert result.command == "cf build"

    def test_summarize(self) -> None:
        result = _render_cf_op({"operation": "summarize"}, {})
        assert result.command == "cf summarize"

    def test_unknown_operation(self) -> None:
        result = _render_cf_op({"operation": "something_else"}, {})
        assert result.command == "cf something_else"


class TestRenderDispatch:
    def test_with_model(self) -> None:
        resolver = _make_resolver("claude-opus-4-20250514")
        result = _render_dispatch({"model": "opus"}, {}, resolver)
        assert result.action_type == ActionType.DISPATCH
        assert result.model == "claude-opus-4-20250514"
        assert result.model_switch == "/model opus"
        assert result.command is None

    def test_without_model(self) -> None:
        resolver = _make_resolver()
        result = _render_dispatch({"model": None}, {}, resolver)
        assert result.model is None
        assert result.model_switch is None

    @pytest.mark.parametrize("key", DISPATCH_IO_KEYS)
    def test_file_and_reply_keys_are_refused_in_prompt_only_mode(self, key: str) -> None:
        resolver = _make_resolver("claude-opus-4-20250514")
        with pytest.raises(PromptOnlyUnsupportedError, match=rf"{key}.*sq run"):
            _render_dispatch({"model": "opus", key: "x"}, {}, resolver)

    def test_empty_allowed_tools_still_renders(self) -> None:
        resolver = _make_resolver("claude-opus-4-20250514")
        result = _render_dispatch({"model": "opus", "allowed_tools": []}, {}, resolver)
        assert result.action_type == ActionType.DISPATCH


class TestRenderReview:
    def test_includes_template_and_model(self) -> None:
        resolver = _make_resolver("glm5-resolved")
        result = _render_review(
            {"template": "slice", "model": "glm5"},
            {"slice": "152"},
            resolver,
        )
        assert result.action_type == ActionType.REVIEW
        assert result.template == "slice"
        assert result.model == "glm5-resolved"
        assert "--template" not in result.command
        assert "--model glm5" in result.command
        assert "--model glm5-resolved" not in result.command
        assert "152" in result.command
        assert result.command == "sq review slice 152 --model glm5"

    def test_recipe_model_renders_by_name_without_resolving(
        self, caplog: pytest.LogCaptureFixture
    ) -> None:
        resolver = MagicMock()
        with caplog.at_level(logging.DEBUG, logger="squadron.pipeline.prompt_renderer"):
            result = _render_review(
                {"template": "code", "model": "haiku-sol-luna"}, {"slice": "434"}, resolver
            )
        assert result.command == "sq review code 434 --model haiku-sol-luna"
        assert result.model == "haiku-sol-luna"
        resolver.resolve.assert_not_called()
        assert not [r for r in caplog.records if r.levelno >= logging.ERROR]


class TestRenderReviewVerbosity:
    @pytest.mark.parametrize(
        "verbosity,check",
        [
            (0, lambda cmd: "-v" not in cmd.split()),
            (1, lambda cmd: cmd.endswith("-v")),
            (2, lambda cmd: cmd.endswith("-vv")),
        ],
    )
    def test_verbosity_levels(self, verbosity: int, check: object) -> None:
        resolver = _make_resolver("glm5-resolved")
        result = _render_review(
            {"template": "slice", "model": "glm5"},
            {"slice": "152"},
            resolver,
            verbosity=verbosity,
        )
        assert check(result.command), f"verbosity={verbosity} failed: {result.command}"


class TestRenderCheckpoint:
    @pytest.mark.parametrize(
        "trigger",
        ["on-concerns", "on-fail", "always", "never"],
    )
    def test_trigger_types(self, trigger: str) -> None:
        result = _render_checkpoint({"trigger": trigger}, {})
        assert result.action_type == ActionType.CHECKPOINT
        assert result.trigger == trigger

    def test_default_trigger(self) -> None:
        result = _render_checkpoint({}, {})
        assert result.trigger == "on-concerns"

    def test_on_concerns_instruction_content(self) -> None:
        result = _render_checkpoint({"trigger": "on-concerns"}, {"run_id": "run-abc"})
        assert "Checkpoint (on-concerns)" in result.instruction
        assert "If the review verdict is CONCERNS or FAIL, take Accept" in result.instruction
        assert "sq run --resume run-abc" in result.instruction

    def test_on_fail_instruction_content(self) -> None:
        result = _render_checkpoint({"trigger": "on-fail"}, {"run_id": "run-abc"})
        assert "If the review verdict is FAIL, take Accept" in result.instruction
        assert "CONCERNS" not in result.instruction

    def test_always_instruction_content(self) -> None:
        result = _render_checkpoint({"trigger": "always"}, {"run_id": "run-abc"})
        # The author asked for a person: it stops, with no verdict condition.
        assert "stop, present the review findings" in result.instruction
        assert "sq run --resume run-abc" in result.instruction
        assert "verdict" not in result.instruction
        assert "do not stop to ask" not in result.instruction

    @pytest.mark.parametrize("trigger", ["on-concerns", "on-fail"])
    def test_a_checkpoint_tells_the_executor_to_accept_not_to_ask(self, trigger: str) -> None:
        """Audit 2026-12-22 F06: the text said both "always pause" and "choose"."""
        instruction = _render_checkpoint({"trigger": trigger}, {"run_id": "r1"}).instruction

        assert "pause for user decision" not in instruction
        assert "Override" not in instruction
        assert "You are the executor; do not stop to ask." in instruction
        assert f"Exit only when going on needs {block_reasons_sentence()}" in instruction

    def test_never_instruction_unchanged(self) -> None:
        result = _render_checkpoint({"trigger": "never"}, {})
        assert "skip" in result.instruction.lower() or "never" in result.instruction.lower()
        assert "[a] Accept" not in result.instruction


class TestRenderCommit:
    def test_renders_sq_commit_with_the_step_target(self) -> None:
        result = _render_commit(
            {"commit_subject": "design", "slice": "105", "review_template": "slice"}, {}
        )
        assert result.action_type == ActionType.COMMIT
        assert result.command == "sq _commit --subject design --slice 105 --template slice"

    def test_never_renders_git_add_all(self) -> None:
        result = _render_commit({"commit_subject": "code", "slice": "105"}, {})
        assert "git add" not in result.command

    def test_devlog_takes_the_slice_from_pipeline_params(self) -> None:
        result = _render_commit({"commit_subject": "devlog"}, {"slice": "105"})
        assert result.command == "sq _commit --subject devlog --slice 105"

    def test_devlog_has_no_template_or_round(self) -> None:
        result = _render_commit({"commit_subject": "devlog"}, {"slice": "105"})
        assert "--template" not in result.command
        assert "--round" not in result.command

    def test_initiative_scoped_commit_renders_the_plan(self) -> None:
        result = _render_commit(
            {"commit_subject": "architecture", "plan": "180", "review_template": "arch"}, {}
        )
        assert result.command == "sq _commit --subject architecture --plan 180 --template arch"

    def test_a_record_valued_slice_param_is_not_rendered(self) -> None:
        """Inside an each the pipeline's slice param is a record; it is not an index."""
        result = _render_commit({"commit_subject": "devlog"}, {"slice": {"index": 105}})
        assert "--slice" not in result.command

    def test_explicit_paths_and_message_render_for_a_user_commit(self) -> None:
        result = _render_commit({"paths": ["a.md", "b c.md"], "message": "docs: x"}, {})
        assert result.command == "sq _commit --path a.md --path 'b c.md' --message 'docs: x'"

    def test_no_subject_and_no_paths_renders_bare_for_the_command_to_refuse(self) -> None:
        """``sq _commit`` refuses it with the action's own text, as the SDK run does."""
        assert _render_commit({}, {}).command == "sq _commit"


class TestRenderBranch:
    def test_enter_and_merge_render_sq_branch(self) -> None:
        enter = _render_branch({"op": "enter", "slice": "105"}, {})
        merge = _render_branch({"op": "merge", "slice": "105", "accept": "review.pass"}, {})

        assert enter.action_type == ActionType.BRANCH
        assert enter.command == "sq _branch enter --slice 105"
        assert merge.command == "sq _branch merge --slice 105 --accept review.pass"

    def test_slice_falls_back_to_the_pipeline_param(self) -> None:
        result = _render_branch({"op": "enter"}, {"slice": "152"})
        assert result.command == "sq _branch enter --slice 152"

    def test_missing_slice_raises(self) -> None:
        with pytest.raises(ValueError, match="needs a slice index"):
            _render_branch({"op": "enter"}, {})

    def test_branch_step_renders_through_the_step_pipeline(self) -> None:
        config: dict[str, object] = {"op": "merge", "accept": "{accept-threshold}"}
        step = StepConfig(step_type="branch", name="branch-0", config=config)

        result = render_step_instructions(
            step,
            step_index=0,
            total_steps=1,
            params={"slice": "152", "accept-threshold": "review.pass"},
            resolver=_make_resolver(),
            run_id="run-test",
            cwd=".",
        )

        assert [a.command for a in result.actions] == [
            "sq _branch merge --slice 152 --accept review.pass"
        ]


class TestRenderLoopRoundCommit:
    """The loop-round hook for #145; same params the executor uses."""

    def _p4_loop_body(self) -> list[StepConfig]:
        return [
            StepConfig(step_type="dispatch", name="revise", config={"model": "{model}"}),
            StepConfig(
                step_type="review",
                name="review-1",
                config={"template": "slice", "model": "m", "slice": "{slice}"},
            ),
        ]

    def test_p4_round_fills_subject_template_and_round(self) -> None:
        result = render_loop_round_commit(self._p4_loop_body(), {"slice": "105"}, 2)
        assert result.command == "sq _commit --subject design --slice 105 --template slice --round 2"

    def test_round_without_a_review_fails_with_the_executors_message(self) -> None:
        body = [StepConfig(step_type="dispatch", name="revise", config={})]
        with pytest.raises(CommitScopeUnknownError, match="no review in round 3"):
            render_loop_round_commit(body, {"slice": "105"}, 3)


class TestRenderDevlog:
    def test_auto_mode(self) -> None:
        result = _render_devlog({"mode": "auto"}, {})
        assert result.action_type == ActionType.DEVLOG
        assert "auto" in result.instruction

    def test_default_mode(self) -> None:
        result = _render_devlog({}, {})
        assert "auto" in result.instruction


class TestRenderSummary:
    @patch("squadron.pipeline.prompt_renderer.load_compaction_template")
    @patch("squadron.pipeline.prompt_renderer.render_instructions")
    def test_with_model_and_emit(self, mock_render: MagicMock, mock_load: MagicMock) -> None:
        mock_load.return_value = MagicMock()
        mock_render.return_value = "Summarize recent work"
        resolver = _make_resolver("minimax-resolved")

        result = _render_summary(
            {
                "template": "minimal-sdk",
                "model": "minimax31-flash",
                "emit": ["stdout", "clipboard"],
            },
            {"slice": "165"},
            resolver,
        )

        assert result.action_type == ActionType.SUMMARY
        assert result.template == "minimal-sdk"
        assert result.model == "minimax-resolved"
        assert result.model_switch == "/model minimax31-flash"
        assert result.resolved_instructions == "Summarize recent work"
        assert result.emit == ["stdout", "clipboard"]
        assert result.command is None  # no shell command

    @patch("squadron.pipeline.prompt_renderer.load_compaction_template")
    @patch("squadron.pipeline.prompt_renderer.render_instructions")
    def test_without_model_or_emit(self, mock_render: MagicMock, mock_load: MagicMock) -> None:
        mock_load.return_value = MagicMock()
        mock_render.return_value = "instructions"
        resolver = _make_resolver()

        result = _render_summary({}, {}, resolver)
        assert result.model is None
        assert result.model_switch is None
        assert result.emit is None

    def test_missing_template(self) -> None:
        resolver = _make_resolver()
        result = _render_summary({"template": "nonexistent_xyz"}, {}, resolver)
        assert "not found" in result.resolved_instructions

    @patch("squadron.pipeline.prompt_renderer.load_compaction_template")
    @patch("squadron.pipeline.prompt_renderer.render_instructions")
    def test_emit_with_rotate(self, mock_render: MagicMock, mock_load: MagicMock) -> None:
        mock_load.return_value = MagicMock()
        mock_render.return_value = "instructions"
        resolver = _make_resolver()

        result = _render_summary({"template": "minimal-sdk", "emit": ["rotate"]}, {}, resolver)
        assert result.emit == ["rotate"]

    # T12 — profile branching tests

    @patch("squadron.pipeline.prompt_renderer.load_compaction_template")
    @patch("squadron.pipeline.prompt_renderer.render_instructions")
    def test_sdk_profile_emits_model_switch(self, mock_render: MagicMock, mock_load: MagicMock) -> None:
        """SDK profile alias → model_switch set, command is None."""
        mock_load.return_value = MagicMock()
        mock_render.return_value = "instructions"
        resolver = _make_resolver("haiku-model-id", "sdk")

        result = _render_summary({"model": "haiku"}, {}, resolver)

        assert result.model_switch == "/model haiku"
        assert result.command is None

    @patch("squadron.pipeline.prompt_renderer.load_compaction_template")
    @patch("squadron.pipeline.prompt_renderer.render_instructions")
    def test_unannotated_alias_emits_model_switch(
        self, mock_render: MagicMock, mock_load: MagicMock
    ) -> None:
        """profile=None (unannotated alias) is treated as SDK → model_switch."""
        mock_load.return_value = MagicMock()
        mock_render.return_value = "instructions"
        resolver = _make_resolver("some-id", None)

        result = _render_summary({"model": "some-alias"}, {}, resolver)

        assert result.model_switch == "/model some-alias"
        assert result.command is None

    @patch("squadron.pipeline.prompt_renderer.load_compaction_template")
    @patch("squadron.pipeline.prompt_renderer.render_instructions")
    def test_non_sdk_profile_emits_command(self, mock_render: MagicMock, mock_load: MagicMock) -> None:
        """Non-SDK profile → command set with sq _summary-run, model_switch is None."""
        mock_load.return_value = MagicMock()
        mock_render.return_value = "instructions"
        resolver = _make_resolver("minimax-01", "openrouter")

        result = _render_summary({"model": "minimax31-flash", "template": "minimal-sdk"}, {}, resolver)

        assert result.model_switch is None
        assert result.command is not None
        assert result.command.startswith("sq _summary-run")
        assert "--template" in result.command
        assert "--profile openrouter" in result.command
        assert "--model minimax-01" in result.command

    @patch("squadron.pipeline.prompt_renderer.load_compaction_template")
    @patch("squadron.pipeline.prompt_renderer.render_instructions")
    def test_non_sdk_profile_quotes_params(self, mock_render: MagicMock, mock_load: MagicMock) -> None:
        """Shell-special param values are quoted so shlex.split recovers them."""
        import shlex

        mock_load.return_value = MagicMock()
        mock_render.return_value = "instructions"
        resolver = _make_resolver("minimax-01", "openrouter")

        result = _render_summary(
            {"model": "minimax31-flash"},
            {"slice": "a slice with spaces"},
            resolver,
        )

        assert result.command is not None
        # shlex.split must recover the param value intact
        parsed = shlex.split(result.command)
        param_idx = parsed.index("--param")
        kv = parsed[param_idx + 1]
        assert kv == "slice=a slice with spaces"


class TestFallbackUnknownAction:
    def test_unknown_type_returns_generic_instruction(self) -> None:
        from squadron.pipeline.prompt_renderer import _build_action_instruction

        resolver = _make_resolver()
        result = _build_action_instruction("mystery-action", {}, {}, resolver)
        assert result.action_type == "mystery-action"
        assert "mystery-action" in result.instruction


# ---------------------------------------------------------------------------
# T6: render_step_instructions tests
# ---------------------------------------------------------------------------


class TestRenderStepInstructions:
    def test_design_phase_step(self) -> None:
        """Design step with phase 4, model opus, review slice/glm5, checkpoint."""
        resolver = MagicMock()

        def _resolve(
            action_model: str | None = None, step_model: str | None = None
        ) -> tuple[str, str | None]:
            models = {"opus": "claude-opus-4-20250514", "glm5": "glm5-resolved"}
            if action_model and action_model in models:
                return (models[action_model], None)
            return ("default-model", None)

        resolver.resolve.side_effect = _resolve
        resolver.resolve_full.side_effect = lambda action_model=None, step_model=None: ResolvedModel(
            *_resolve(action_model, step_model)
        )

        step = StepConfig(
            step_type="design",
            name="design-0",
            config={
                "phase": 4,
                "model": "opus",
                "review": {"template": "slice", "model": "glm5"},
                "checkpoint": "on-concerns",
            },
        )

        result = render_step_instructions(
            step,
            step_index=0,
            total_steps=6,
            params={"slice": "152"},
            resolver=resolver,
            run_id="run-test",
            cwd=".",
        )

        assert result.run_id == "run-test"
        assert result.step_name == "design-0"
        assert result.step_type == "design"
        assert result.step_index == 0
        assert result.total_steps == 6

        # 7 actions: set_phase, set_slice, build, dispatch, review, checkpoint, commit
        assert len(result.actions) == 7

        types = [a.action_type for a in result.actions]
        assert types == [
            "cf-op",
            "cf-op",
            "cf-op",
            "dispatch",
            "review",
            "checkpoint",
            "commit",
        ]

        # set_slice resolves {slice} param
        set_slice = result.actions[0]
        assert set_slice.command == "cf set slice 152"

        # Dispatch has opus model
        dispatch = result.actions[3]
        assert dispatch.model == "claude-opus-4-20250514"
        assert dispatch.model_switch == "/model opus"

        # Review has slice template and glm5 model
        review = result.actions[4]
        assert review.template == "slice"
        assert review.model == "glm5-resolved"

        # Checkpoint has on-concerns trigger
        checkpoint = result.actions[5]
        assert checkpoint.trigger == "on-concerns"

    def test_compact_step(self) -> None:
        """Compact step renders as a compact action with /compact trigger."""
        resolver = _make_resolver()

        step = StepConfig(
            step_type="compact",
            name="compact-2",
            config={},
        )

        result = render_step_instructions(
            step,
            step_index=2,
            total_steps=6,
            params={"slice": "152"},
            resolver=resolver,
            run_id="run-test",
            cwd=".",
        )

        assert len(result.actions) == 1
        compact = result.actions[0]
        assert compact.action_type == "compact"
        assert compact.trigger == "/compact"

    def test_compact_step_with_instructions(self) -> None:
        """Compact step with instructions appends them to the trigger."""
        resolver = _make_resolver()

        step = StepConfig(
            step_type="compact",
            name="compact-2",
            config={"instructions": "keep recent work verbatim"},
        )

        result = render_step_instructions(
            step, step_index=2, total_steps=6, params={}, resolver=resolver, run_id="run-test", cwd="."
        )

        assert len(result.actions) == 1
        compact = result.actions[0]
        assert compact.action_type == "compact"
        assert compact.trigger is not None
        assert "keep recent work verbatim" in compact.trigger

    def test_compact_yaml_emits_compact_not_summary(self) -> None:
        """Slice 169: compact: YAML step now renders as compact action, not summary."""
        resolver = _make_resolver()

        step = StepConfig(
            step_type="compact",
            name="compact-step",
            config={},
        )

        result = render_step_instructions(
            step,
            step_index=2,
            total_steps=6,
            params={"slice": "152"},
            resolver=resolver,
            run_id="run-test",
            cwd=".",
        )

        assert len(result.actions) == 1
        action = result.actions[0]
        assert action.action_type == "compact"
        # Must not render as summary or include rotate emit
        assert action.action_type != "summary"
        assert action.emit is None or "rotate" not in action.emit

    def test_devlog_step(self) -> None:
        """Devlog step with auto mode."""
        resolver = _make_resolver()

        step = StepConfig(
            step_type="devlog",
            name="devlog-5",
            config={"mode": "auto"},
        )

        result = render_step_instructions(
            step,
            step_index=5,
            total_steps=6,
            params={"slice": "152"},
            resolver=resolver,
            run_id="run-test",
            cwd=".",
        )

        assert [a.action_type for a in result.actions] == ["devlog", "commit"]
        assert result.actions[1].command == "sq _commit --subject devlog --slice 152"
        assert "auto" in result.actions[0].instruction

    def test_step_without_review(self) -> None:
        """Phase step without review omits review/checkpoint."""
        resolver = _make_resolver()

        step = StepConfig(
            step_type="design",
            name="design-0",
            config={"phase": 4, "model": "sonnet"},
        )

        result = render_step_instructions(
            step, step_index=0, total_steps=1, params={}, resolver=resolver, run_id="run-test", cwd="."
        )

        types = [a.action_type for a in result.actions]
        assert "review" not in types
        assert "checkpoint" not in types
        # set_phase, set_slice, build, dispatch, commit
        assert len(result.actions) == 5

    def test_to_json_round_trip(self) -> None:
        """Verify the full output can round-trip through JSON."""
        resolver = _make_resolver()

        step = StepConfig(
            step_type="devlog",
            name="devlog-0",
            config={"mode": "auto"},
        )

        result = render_step_instructions(
            step, step_index=0, total_steps=1, params={}, resolver=resolver, run_id="run-test", cwd="."
        )

        raw = result.to_json()
        parsed = json.loads(raw)
        assert parsed["step_name"] == "devlog-0"
        assert [a["action_type"] for a in parsed["actions"]] == ["devlog", "commit"]


class TestRenderSummaryEffort:
    """Slice 931 D11: the CLI summary gets the alias's effort, as the pipeline's does."""

    @patch("squadron.pipeline.prompt_renderer.load_compaction_template")
    @patch("squadron.pipeline.prompt_renderer.render_instructions")
    def test_non_sdk_command_carries_the_alias_effort(
        self, mock_render: MagicMock, mock_load: MagicMock
    ) -> None:
        import shlex

        mock_load.return_value = MagicMock()
        mock_render.return_value = "instructions"
        resolver = _make_resolver("glm-id", "openrouter", Effort.low)

        result = _render_summary({"model": "glm-flash-low"}, {}, resolver)

        assert result.command is not None
        parsed = shlex.split(result.command)
        assert parsed[parsed.index("--effort") + 1] == "low"

    @patch("squadron.pipeline.prompt_renderer.load_compaction_template")
    @patch("squadron.pipeline.prompt_renderer.render_instructions")
    def test_command_has_no_effort_when_the_alias_sets_none(
        self, mock_render: MagicMock, mock_load: MagicMock
    ) -> None:
        mock_load.return_value = MagicMock()
        mock_render.return_value = "instructions"

        result = _render_summary({"model": "glm-flash"}, {}, _make_resolver("glm-id", "openrouter"))

        assert result.command is not None
        assert "--effort" not in result.command


class TestAskedEffort:
    """Slice 958 D7: the printed commands carry the step's level, and one is refused where
    the step would run in the user's own session. Aliases are the shipped ones."""

    @pytest.mark.parametrize(("asked", "sent"), [("low", "low"), (None, "medium"), ("", "medium")])
    @pytest.mark.parametrize("render", [_render_dispatch, _render_summary])
    def test_the_command_has_the_asked_level_else_the_alias_level(
        self, render: Callable[..., ActionInstruction], asked: str | None, sent: str
    ) -> None:
        result = render({"model": "neon-medium", STEP_EFFORT_KEY: asked}, {}, ModelResolver())

        assert result.command is not None
        parsed = shlex.split(result.command)
        assert parsed[parsed.index("--effort") + 1] == sent

    @pytest.mark.parametrize("model", ["sonnet", None])
    @pytest.mark.parametrize("render", [_render_dispatch, _render_summary])
    def test_a_step_in_the_users_session_is_refused_only_with_a_level(
        self, render: Callable[..., ActionInstruction], model: str | None
    ) -> None:
        with pytest.raises(PromptOnlyUnsupportedError, match="effort low cannot be set.*sq run"):
            render({"model": model, STEP_EFFORT_KEY: "low"}, {}, ModelResolver())

        result = render({"model": model}, {}, ModelResolver())
        assert result.command is None
        assert result.model_switch == (f"/model {model}" if model else None)

    @pytest.mark.parametrize("model", ["haiku", "haiku-line-pass", None])
    def test_the_review_command_has_the_level(self, model: str | None) -> None:
        config: dict[str, object] = {"template": "code", "model": model, STEP_EFFORT_KEY: "low"}
        result = _render_review(config, {"slice": "152"}, ModelResolver())

        named = f" --model {model}" if model else ""
        assert result.command == f"sq review code 152{named} --effort low"

    @pytest.mark.parametrize(
        ("model", "refused"),
        [("ember-deepseek", PromptOnlyUnsupportedError), ("glm-flash", EffortRefusedError)],
    )
    def test_a_review_its_model_cannot_run_at_the_level_prints_no_command(
        self, model: str, refused: type[Exception]
    ) -> None:
        config: dict[str, object] = {"template": "code", "model": model, STEP_EFFORT_KEY: "medium"}
        with pytest.raises(refused, match="does not take effort 'medium'"):
            _render_review(config, {"slice": "152"}, ModelResolver())

    def test_the_cli_prints_a_refused_level_and_exits(
        self, capsys: pytest.CaptureFixture[str], caplog: pytest.LogCaptureFixture
    ) -> None:
        refusal = EffortRefusedError("gemma4 takes no effort level")
        with (
            patch.object(run_module, "render_step_instructions", side_effect=refusal),
            pytest.raises(typer.Exit) as exited,
        ):
            run_module._render_prompt_only_step(  # pyright: ignore[reportPrivateUsage]
                StepConfig(step_type="dispatch", name="work", config={}),
                step_index=0,
                total_steps=1,
                params={},
                resolver=ModelResolver(),
                run_id="run-1",
                verbosity=0,
            )

        assert exited.value.exit_code == 1
        assert "step 'work': gemma4 takes no effort level" in capsys.readouterr().err
        assert not [record for record in caplog.records if record.exc_info]


@pytest.mark.parametrize("step_type", ["each", "loop", "fan_out"])
def test_executor_only_step_warns_that_prompt_only_skips_it(
    step_type: str, caplog: pytest.LogCaptureFixture
) -> None:
    """Issue 145: these steps render nothing in prompt-only mode, which must be said."""
    import logging

    step = StepConfig(step_type=step_type, name="revise-code", config={})
    step_impl = MagicMock()
    step_impl.expand.return_value = []

    with (
        patch("squadron.pipeline.prompt_renderer.get_step_type", return_value=step_impl),
        caplog.at_level(logging.WARNING, logger="squadron.pipeline.prompt_renderer"),
    ):
        instructions = render_step_instructions(
            step, step_index=0, total_steps=1, params={}, resolver=MagicMock(), run_id="r1", cwd="."
        )

    assert instructions.actions == []
    (record,) = [r for r in caplog.records if r.levelno == logging.WARNING]
    assert f"'revise-code' ({step_type})" in record.getMessage()
    assert "not rendered in prompt-only mode" in record.getMessage()


def test_other_empty_step_does_not_warn(caplog: pytest.LogCaptureFixture) -> None:
    import logging

    step = StepConfig(step_type="summary", name="s", config={})
    step_impl = MagicMock()
    step_impl.expand.return_value = []

    with (
        patch("squadron.pipeline.prompt_renderer.get_step_type", return_value=step_impl),
        caplog.at_level(logging.WARNING, logger="squadron.pipeline.prompt_renderer"),
    ):
        render_step_instructions(
            step, step_index=0, total_steps=1, params={}, resolver=MagicMock(), run_id="r1", cwd="."
        )

    assert not caplog.records


# ---------------------------------------------------------------------------
# Fix step (slice 423 D9)
# ---------------------------------------------------------------------------


def _render_fix(
    cwd: str | None,
    *,
    issue_file: str = "",
    commit_to: str = "target",
    outside_text: str = "refuse",
) -> list[ActionInstruction]:
    step = StepConfig(
        step_type="fix",
        name="fix-0",
        config={
            "issue": "{issue}",
            "model": "{model}",
            "issue-file": "{issue-file}",
            "commit-to": "{commit-to}",
            "outside-text": "{outside-text}",
        },
    )
    return render_step_instructions(
        step,
        step_index=0,
        total_steps=1,
        params={
            "issue": "#301",
            "model": "sonnet",
            "issue-file": issue_file,
            "commit-to": commit_to,
            "outside-text": outside_text,
        },
        resolver=_make_resolver(),
        run_id="run-test",
        cwd=cwd,
    ).actions


class TestRenderFix:
    def test_the_three_actions_render_the_exact_commands(self, temp_git_repo: Path) -> None:
        head = run_test_git(temp_git_repo, "rev-parse", "HEAD").strip()

        context, dispatch, commit = _render_fix(str(temp_git_repo))

        assert [a.action_type for a in (context, dispatch, commit)] == [
            ActionType.FIX_CONTEXT,
            ActionType.DISPATCH,
            ActionType.COMMIT,
        ]
        assert context.command == "sq _fix-prompt --issue '#301' --commit-to target"
        assert dispatch.command is None
        assert commit.command == (
            "sq _commit --subject fix --issue '#301' --commit-to target "
            f"--start-head {head} --start-branch main --report-file '{{tmp_path}}'"
        )

    def test_issue_file_is_passed_and_io_dir_never_is(self, temp_git_repo: Path) -> None:
        context, _, _ = _render_fix(str(temp_git_repo), issue_file="issue.md", commit_to="current")

        assert context.command == (
            "sq _fix-prompt --issue '#301' --issue-file issue.md --commit-to current"
        )
        assert "--io-dir" not in (context.command or "")

    def test_outside_text_is_passed_when_it_is_not_the_default(self, temp_git_repo: Path) -> None:
        context, _, _ = _render_fix(str(temp_git_repo), outside_text="use")

        assert context.command == (
            "sq _fix-prompt --issue '#301' --outside-text use --commit-to target"
        )

    def test_head_and_branch_are_the_repos_at_render_time(self, temp_git_repo: Path) -> None:
        run_test_git(temp_git_repo, "checkout", "-q", "-b", "work")
        run_test_git(temp_git_repo, "commit", "-q", "--allow-empty", "-m", "second")
        head = run_test_git(temp_git_repo, "rev-parse", "HEAD").strip()

        *_, commit = _render_fix(str(temp_git_repo))

        assert f"--start-head {head} --start-branch work " in (commit.command or "")

    def test_missing_cwd_is_unsupported(self) -> None:
        with pytest.raises(PromptOnlyUnsupportedError, match="working directory"):
            _render_fix(None)

    def test_detached_head_is_unsupported(self, temp_git_repo: Path) -> None:
        run_test_git(temp_git_repo, "checkout", "-q", "--detach")
        with pytest.raises(PromptOnlyUnsupportedError, match="detached"):
            _render_fix(str(temp_git_repo))

    def test_unreadable_head_is_unsupported(self, tmp_path: Path) -> None:
        run_test_git(tmp_path, "init", "-q", "-b", "main")  # no commits: HEAD cannot be read
        with pytest.raises(PromptOnlyUnsupportedError, match="cannot read HEAD"):
            _render_fix(str(tmp_path))


class TestMergeLoop:
    """A merge loop is one attempt in prompt-only mode (slice 204 D9)."""

    def _render(self, params: dict[str, object], **config: object) -> StepInstructions:
        body: list[dict[str, object]] = [
            {"dispatch": {"name": "fix", "model": "sonnet", "feedback": "merge"}},
            {"branch": {"op": "update"}},
            {"checks": None},
            {"review": {"template": "code", "round_scope": "unreviewed"}},
            {"branch": {"op": "merge", "accept": "{accept-threshold}"}},
        ]
        loop: dict[str, object] = {
            "when": "{merge}",
            "max": 3,
            "until": "action.success",
            "steps": body,
            **config,
        }
        return render_step_instructions(
            StepConfig(step_type="loop", name="merge", config=loop),
            step_index=0,
            total_steps=1,
            params={"slice": "152", "accept-threshold": "review.pass", **params},
            resolver=_make_resolver(),
            run_id="run-test",
            cwd=".",
        )

    def test_it_renders_the_three_commands_once_in_order(
        self, caplog: pytest.LogCaptureFixture
    ) -> None:
        with caplog.at_level(logging.INFO, logger="squadron.pipeline"):
            result = self._render({"merge": "true"})

        assert [action.command for action in result.actions] == [
            "sq _branch update --slice 152",
            "sq _checks",
            "sq _branch merge --slice 152 --accept review.pass",
        ]
        assert "show what failed and stop" in result.actions[1].instruction
        [record] = caplog.records
        assert record.levelno == logging.INFO
        assert "without: fix, review-3" in record.getMessage()

    def test_when_false_renders_nothing_without_a_warning(
        self, caplog: pytest.LogCaptureFixture
    ) -> None:
        result = self._render({"merge": "false"})

        assert result.actions == []
        assert [r for r in caplog.records if r.levelno >= logging.WARNING] == []

    def test_an_unusable_when_is_a_named_refusal(self) -> None:
        with pytest.raises(PromptOnlyUnsupportedError, match="'when' must be true or false"):
            self._render({"merge": "maybe"})

    @pytest.mark.parametrize(
        "config",
        [
            {"until": "review.pass"},
            {"steps": [{"checks": None}, {"branch": {"op": "update"}}]},
        ],
    )
    def test_any_other_loop_is_still_not_rendered(
        self, config: dict[str, object], caplog: pytest.LogCaptureFixture
    ) -> None:
        result = self._render({"merge": "true"}, **config)

        assert result.actions == []
        [record] = [r for r in caplog.records if r.levelno == logging.WARNING]
        assert "is not rendered in prompt-only mode" in record.getMessage()
