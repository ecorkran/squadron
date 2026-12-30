"""Tests for ReviewAction."""

from __future__ import annotations

import logging
import os
import threading
from collections.abc import Iterator
from datetime import datetime
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from squadron.core.models import Effort
from squadron.pipeline.actions.protocol import Action
from squadron.pipeline.actions.review import ReviewAction
from squadron.pipeline.control_params import PARENT_CONFLICT_RULING
from squadron.pipeline.failure_kind import (
    FAILURE_KIND_KEY,
    USAGE_LIMIT_RESETS_AT_KEY,
    FailureKind,
    pauses_run,
)
from squadron.pipeline.models import ActionContext
from squadron.pipeline.resolver import ModelResolutionError, ModelResolver, ResolvedModel
from squadron.pipeline.usage_capture import UsageCapture
from squadron.providers.base import ProfileName, ProviderCapabilities
from squadron.providers.sdk.rate_limit import UsageLimitReached
from squadron.review.models import (
    ReviewFinding,
    ReviewResult,
    Severity,
    Verdict,
)
from squadron.review.rules import RulesSource
from squadron.review.templates import InputDef, ReviewTemplate

_P = "squadron.pipeline.actions.review"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_context(**overrides: object) -> ActionContext:
    """Build an ActionContext with review-specific defaults."""
    resolver = MagicMock()
    resolver.resolve_full.return_value = ResolvedModel("claude-sonnet-4-20250514", None)
    defaults: dict[str, object] = {
        "pipeline_name": "test-pipeline",
        "run_id": "run-12345678",
        "params": {
            "template": "code",
        },
        "step_name": "review-step",
        "step_index": 0,
        "prior_outputs": {},
        "resolver": resolver,
        "cf_client": MagicMock(),
        "cwd": "/tmp/test",
        "usage_capture": UsageCapture(set()),
    }
    defaults.update(overrides)
    return ActionContext(**defaults)  # type: ignore[arg-type]


def _make_review_result(
    verdict: Verdict = Verdict.CONCERNS,
    model: str | None = "claude-sonnet-4-20250514",
    score: float | None = None,
    criteria: dict[str, float] | None = None,
) -> ReviewResult:
    """Build a canned ReviewResult with structured findings."""
    return ReviewResult(
        verdict=verdict,
        findings=[
            ReviewFinding(
                severity=Severity.CONCERN,
                title="Missing error handling",
                description="No try/except.",
                file_ref="src/foo.py:10",
                category="error-handling",
                location="src/foo.py:10",
            ),
        ],
        raw_output="## Review\nCONCERNS\n",
        template_name="code",
        input_files={"cwd": "/tmp/test"},
        timestamp=datetime(2026, 4, 1, 12, 0, 0),
        model=model,
        score=score,
        criteria=criteria,
    )


def _mock_template() -> ReviewTemplate:
    mock = MagicMock(spec=ReviewTemplate, name="code")
    mock.name = "code"  # Mock's own name= argument sets no attribute
    mock.required_inputs = []
    mock.optional_inputs = []
    mock.judge = None
    mock.is_judge = False
    mock.model = None
    mock.profile = None
    return mock


# ---------------------------------------------------------------------------
# Basic properties
# ---------------------------------------------------------------------------


class TestReviewActionBasics:
    def test_action_type(self) -> None:
        assert ReviewAction().action_type == "review"

    def test_protocol_compliance(self) -> None:
        assert isinstance(ReviewAction(), Action)


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------


class TestReviewValidation:
    def test_missing_template(self) -> None:
        errors = ReviewAction().validate({})
        assert len(errors) == 1
        assert errors[0].field == "template"

    def test_valid_config(self) -> None:
        errors = ReviewAction().validate({"template": "code"})
        assert errors == []


# ---------------------------------------------------------------------------
# Execute — happy path
# ---------------------------------------------------------------------------


class TestReviewExecuteHappyPath:
    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_happy_path(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
    ) -> None:
        mock_get_template.return_value = _mock_template()
        mock_run_review.return_value = _make_review_result()

        ctx = _make_context()
        result = await ReviewAction().execute(ctx)

        assert result.success is True
        assert result.action_type == "review"

    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_verdict_populated(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
    ) -> None:
        mock_get_template.return_value = _mock_template()
        mock_run_review.return_value = _make_review_result(Verdict.CONCERNS)

        result = await ReviewAction().execute(_make_context())
        assert result.verdict == "CONCERNS"

    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_findings_as_dicts(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
    ) -> None:
        mock_get_template.return_value = _mock_template()
        mock_run_review.return_value = _make_review_result()

        result = await ReviewAction().execute(_make_context())
        assert len(result.findings) == 1
        assert isinstance(result.findings[0], dict)
        f = result.findings[0]
        assert f["id"] == "F001"  # type: ignore[index]
        assert f["severity"] == "concern"  # type: ignore[index]

    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_response_in_outputs(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
    ) -> None:
        mock_get_template.return_value = _mock_template()
        review_result = _make_review_result()
        mock_run_review.return_value = review_result

        result = await ReviewAction().execute(_make_context())
        assert result.outputs["response"] == review_result.raw_output


# ---------------------------------------------------------------------------
# Execute — numeric scoring foundation (slice 300)
# ---------------------------------------------------------------------------


class TestReviewScoreThreading:
    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_score_and_criteria_threaded(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
    ) -> None:
        mock_get_template.return_value = _mock_template()
        mock_run_review.return_value = _make_review_result(score=87.5, criteria={"alignment": 90.0})

        result = await ReviewAction().execute(_make_context())
        assert result.score == 87.5
        assert result.criteria == {"alignment": 90.0}

    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_score_less_result_yields_none(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
    ) -> None:
        mock_get_template.return_value = _mock_template()
        mock_run_review.return_value = _make_review_result()

        result = await ReviewAction().execute(_make_context())
        assert result.score is None
        assert result.criteria is None
        assert result.provenance == "review"


# ---------------------------------------------------------------------------
# Execute — model and profile resolution
# ---------------------------------------------------------------------------


class TestReviewModelResolution:
    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_alias_resolution_stays_on_the_loop_thread(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
    ) -> None:
        # resolve_full can fire the pool-selection callback, which rewrites the run state
        # file; off the loop it could interleave with the heartbeat's write and lose one.
        mock_get_template.return_value = _mock_template()
        mock_run_review.return_value = _make_review_result()
        threads: list[threading.Thread] = []

        def record_thread(*_args: object, **_kwargs: object) -> ResolvedModel:
            threads.append(threading.current_thread())
            return ResolvedModel("claude-sonnet-4-20250514", None)

        ctx = _make_context(params={"template": "code", "model": "opus"})
        ctx.resolver.resolve_full.side_effect = record_thread  # type: ignore[attr-defined]
        await ReviewAction().execute(ctx)
        assert threads == [threading.main_thread()]

    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_resolver_called_with_action_model(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
    ) -> None:
        mock_get_template.return_value = _mock_template()
        mock_run_review.return_value = _make_review_result()

        ctx = _make_context(params={"template": "code", "model": "opus"})
        await ReviewAction().execute(ctx)
        ctx.resolver.resolve_full.assert_called_once_with("opus", None, profile_source=False)

    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_alias_derived_profile(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
    ) -> None:
        mock_get_template.return_value = _mock_template()
        mock_run_review.return_value = _make_review_result()

        ctx = _make_context(params={"template": "code"})
        ctx.resolver.resolve_full.return_value = ResolvedModel("gpt-4o", "openrouter")

        result = await ReviewAction().execute(ctx)
        assert result.metadata["profile"] == "openrouter"

    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_explicit_profile_overrides_alias(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
    ) -> None:
        mock_get_template.return_value = _mock_template()
        mock_run_review.return_value = _make_review_result()

        ctx = _make_context(params={"template": "code", "profile": "openai"})
        ctx.resolver.resolve_full.return_value = ResolvedModel("gpt-4o", "openrouter")

        result = await ReviewAction().execute(ctx)
        assert result.metadata["profile"] == "openai"

    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_default_profile_is_sdk(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
    ) -> None:
        mock_get_template.return_value = _mock_template()
        mock_run_review.return_value = _make_review_result()

        ctx = _make_context(params={"template": "code"})
        ctx.resolver.resolve_full.return_value = ResolvedModel("sonnet", None)

        result = await ReviewAction().execute(ctx)
        assert result.metadata["profile"] == ProfileName.SDK

    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_template_model_rescues_empty_cascade(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
    ) -> None:
        """A judge template's own `model:` default (e.g. judge.slice-vs-arch's
        `opus`) must be reachable when no pipeline/CLI/config level supplies
        one — mirrors the fallback `sq review` already applies via its
        CLI-side cascade (cli/commands/review.py:_resolve_model)."""
        mock_tpl = _mock_template()
        mock_tpl.name = "judge.test"  # not code, which has its own default
        mock_tpl.model = "opus"
        mock_get_template.return_value = mock_tpl
        mock_run_review.return_value = _make_review_result()

        ctx = _make_context(params={"template": "judge.slice-vs-arch"})
        ctx.resolver.resolve_full.side_effect = [
            ModelResolutionError("no model"),
            ResolvedModel("claude-opus-4-8", None),
        ]

        result = await ReviewAction().execute(ctx)
        assert result.success is True
        assert ctx.resolver.resolve_full.call_count == 2
        ctx.resolver.resolve_full.assert_called_with("opus", None, profile_source=False)


class TestReviewAliasParity:
    """Slice 924 D6: a pipeline review reads the alias's tool gate and budget, like the CLI."""

    @pytest.fixture
    def gated_alias(self, tmp_path: Path) -> Iterator[None]:
        toml_file = tmp_path / "models.toml"
        toml_file.write_text(
            "[aliases.gated]\n"
            'profile = "openrouter"\n'
            'model = "x/y"\n'
            "tool_use = false\n"
            "max_output_tokens = 4096\n"
            'effort = "low"\n'
        )
        with patch("squadron.models.aliases.models_toml_path", return_value=toml_file):
            yield

    @pytest.mark.asyncio
    @pytest.mark.usefixtures("gated_alias")
    @pytest.mark.parametrize("via_template_default", [False, True])
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_alias_gate_and_budget_reach_the_review(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
        via_template_default: bool,
    ) -> None:
        mock_tpl = _mock_template()
        mock_tpl.name = "judge.test"  # not code, which has its own default
        mock_tpl.model = "gated" if via_template_default else None
        mock_get_template.return_value = mock_tpl
        mock_run_review.return_value = _make_review_result()
        params: dict[str, object] = {"template": "code"}
        if not via_template_default:
            params["model"] = "gated"

        ctx = _make_context(params=params, resolver=ModelResolver())
        result = await ReviewAction().execute(ctx)

        assert result.success is True
        kwargs = mock_run_review.call_args.kwargs
        assert kwargs["model"] == "x/y"
        assert kwargs["model_allows_tools"] is False
        assert kwargs["max_output_tokens"] == 4096
        # Slice 931: the same alias gives the same effort as the CLI path.
        assert kwargs["effort"] is Effort.low


# ---------------------------------------------------------------------------
# Execute — template inputs passthrough
# ---------------------------------------------------------------------------


class TestReviewInputPassthrough:
    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_passthrough_keys(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
        tmp_path: Path,
    ) -> None:
        mock_get_template.return_value = _mock_template()
        mock_run_review.return_value = _make_review_result()

        # against must name a real file (issue #18 existence guard)
        against_doc = tmp_path / "arch.md"
        against_doc.write_text("# arch\n")

        ctx = _make_context(
            params={
                "template": "code",
                "diff": "main",
                "files": "src/**/*.py",
                "against": str(against_doc),
            }
        )
        # Scope-agnostic test: the fixture's nominal range has no commits
        # behind it, so the empty-scope guard is stubbed out here. Scope
        # refusal has its own tests.
        with (
            patch(f"{_P}.assert_reviewable_scope"),
            patch(f"{_P}.normalize_diff_spec", side_effect=lambda spec, _cwd: spec),
        ):
            await ReviewAction().execute(ctx)

        call_args = mock_run_review.call_args
        inputs = call_args[0][1]
        assert inputs["diff"] == "main"
        assert inputs["files"] == "src/**/*.py"
        assert inputs["against"] == str(against_doc)
        assert inputs["cwd"] == "/tmp/test"

    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_no_pr_key_supplied_still_runs(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
    ) -> None:
        """slice 382, D4: 'pr' is a new optional input on the code template. A pipeline
        step that never supplies it (every step predating this slice, and any non-PR
        review) must keep running exactly as before — the pipeline action path never
        validates supplied keys against a template's optional_inputs, so adding an
        optional input to code.yaml must not, and does not, turn its absence into a
        validation failure.
        """
        mock_get_template.return_value = _mock_template()
        mock_run_review.return_value = _make_review_result()

        ctx = _make_context(params={"template": "code", "diff": "main"})
        with (
            patch(f"{_P}.assert_reviewable_scope"),
            patch(f"{_P}.normalize_diff_spec", side_effect=lambda spec, _cwd: spec),
        ):
            result = await ReviewAction().execute(ctx)

        assert result.success is True
        inputs = mock_run_review.call_args[0][1]
        assert "pr" not in inputs


# ---------------------------------------------------------------------------
# Execute — persistence
# ---------------------------------------------------------------------------


class TestReviewPersistence:
    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.resolve_slice_info")
    async def test_slice_review_outputs_the_reviewed_file(
        self,
        mock_resolve_slice_info: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
        tmp_path: Path,
    ) -> None:
        """Slice 195 D8: `feedback: review` names the file to revise from here."""
        design = "project-documents/user/slices/923-slice.isolation.md"
        arch = "project-documents/user/architecture/900-arch.maintenance.md"
        for rel in (design, arch):
            (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
            (tmp_path / rel).write_text("# doc\n", encoding="utf-8")
        mock_resolve_slice_info.return_value = {
            "index": 923,
            "name": "Isolation",
            "slice_name": "isolation",
            "design_file": design,
            "task_files": [],
            "arch_file": arch,
            "project": "squadron",
        }
        mock_run_review.return_value = _make_review_result()

        ctx = _make_context(params={"template": "slice", "slice": "923"}, cwd=str(tmp_path))
        result = await ReviewAction().execute(ctx)

        assert result.success is True, result.error
        assert result.outputs["input_file"] == design

    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_review_file_persisted(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
    ) -> None:
        mock_get_template.return_value = _mock_template()
        mock_run_review.return_value = _make_review_result()

        result = await ReviewAction().execute(_make_context())
        mock_save.assert_called_once()
        assert result.outputs["review_file"] == "/tmp/reviews/review.md"
        # Slice 195 D12: the saved review carries the pipeline run that wrote it.
        assert mock_save.call_args.args[0].run_id == "run-12345678"

    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", side_effect=OSError("disk full"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_persistence_failure_is_nonfatal(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
    ) -> None:
        mock_get_template.return_value = _mock_template()
        mock_run_review.return_value = _make_review_result()

        result = await ReviewAction().execute(_make_context())
        assert result.success is True
        assert "review_file" not in result.outputs

    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_review_file_carries_revision_number_inside_loop(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
    ) -> None:
        mock_get_template.return_value = _mock_template()
        mock_run_review.return_value = _make_review_result()

        await ReviewAction().execute(_make_context(iteration=2))

        assert mock_save.call_args.kwargs["revision_number"] == 2

    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_review_file_omits_revision_number_outside_loop(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
    ) -> None:
        mock_get_template.return_value = _mock_template()
        mock_run_review.return_value = _make_review_result()

        await ReviewAction().execute(_make_context())  # iteration defaults to 0

        assert mock_save.call_args.kwargs["revision_number"] is None

    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_slice_less_step_saves_through_the_contract(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
    ) -> None:
        """The step path routes through ``save_review_result``, not around it.

        Before slice 383 this branch called ``format_review_markdown`` and
        ``save_review_file`` directly, which is why it was the only save path
        that never ran the refuse-on-failed-archive guard. Pinning the target
        here is what keeps a future refactor from quietly restoring the
        bypass — the byte-identity fixture pins the rendered output, not the
        call path that produced it.
        """
        mock_get_template.return_value = _mock_template()
        mock_run_review.return_value = _make_review_result()

        await ReviewAction().execute(_make_context())

        target = mock_save.call_args.kwargs["target"]
        # Named from the step, exactly as save_review_file's positional
        # step_name/step_index arguments did.
        assert target.filename_stem("code") == "0-review.code.review-step"

    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", side_effect=OSError("prior review could not be archived"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_unarchivable_step_review_is_refused_and_logged_not_silent(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        """The deliberate behaviour change this migration introduces (D2).

        Routing the step path through the contract means it now inherits
        ``archive_existing_review``'s guard: a review whose prior content
        cannot be preserved is refused rather than overwriting it. That
        refusal arrives as ``OSError`` where the old direct call merely
        returned ``None``.

        Three things must hold, and the third is the one worth guarding — a
        failure to persist the secondary artifact must not discard a review
        the provider was already paid for:

        1. nothing is written (the existing file survives);
        2. the refusal is observable at WARNING or above, never silent;
        3. the action still returns its review result.
        """
        mock_get_template.return_value = _mock_template()
        mock_run_review.return_value = _make_review_result()

        with caplog.at_level("WARNING", logger=_P):
            result = await ReviewAction().execute(_make_context())

        assert result.success is True
        assert "review_file" not in result.outputs
        assert result.outputs["response"] == _make_review_result().raw_output
        assert any(r.levelno >= logging.WARNING for r in caplog.records), (
            "a refused write must leave a WARNING-or-above record; a silent "
            "refusal is indistinguishable from a successful save"
        )


# ---------------------------------------------------------------------------
# Execute — error handling
# ---------------------------------------------------------------------------


class TestReviewErrors:
    @pytest.mark.asyncio
    @patch(f"{_P}.get_template", return_value=None)
    @patch(f"{_P}.load_all_templates")
    async def test_template_not_found(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
    ) -> None:
        result = await ReviewAction().execute(_make_context())
        assert result.success is False
        assert "not found" in (result.error or "")

    @pytest.mark.asyncio
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_missing_required_input(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
    ) -> None:
        from squadron.review.templates import InputDef

        mock_tpl = _mock_template()
        mock_tpl.required_inputs = [InputDef(name="input", description="doc to review")]
        mock_get_template.return_value = mock_tpl

        result = await ReviewAction().execute(_make_context())
        assert result.success is False
        assert "missing required input" in (result.error or "").lower()
        assert "input" in (result.error or "")

    @pytest.mark.asyncio
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_nonexistent_input_file_fails_before_review(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        tmp_path: Path,
    ) -> None:
        """A resolved input path that names no real file must fail the action
        before the model is called (issue #18) — previously the review ran
        with the document silently absent and fabricated a verdict."""
        mock_tpl = _mock_template()
        mock_tpl.required_inputs = [InputDef(name="input", description="")]
        mock_get_template.return_value = mock_tpl

        missing = str(tmp_path / "never-written-tasks.md")
        ctx = _make_context(params={"template": "tasks", "input": missing})
        result = await ReviewAction().execute(ctx)

        assert result.success is False
        assert "not found" in (result.error or "")
        assert "never-written-tasks.md" in (result.error or "")
        mock_run_review.assert_not_called()

    @pytest.mark.asyncio
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_model_resolution_error(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
    ) -> None:
        mock_get_template.return_value = _mock_template()

        ctx = _make_context()
        ctx.resolver.resolve_full.side_effect = ModelResolutionError("no model")

        result = await ReviewAction().execute(ctx)
        assert result.success is False
        assert "no model" in (result.error or "")

    @pytest.mark.asyncio
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_model_resolution_error_with_no_template_default_still_fails(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
    ) -> None:
        """A template with no `model:` default must not mask the resolver error."""
        mock_tpl = _mock_template()
        mock_tpl.name = "judge.test"  # not code, which has its own default
        mock_tpl.model = None
        mock_get_template.return_value = mock_tpl

        ctx = _make_context()
        ctx.resolver.resolve_full.side_effect = ModelResolutionError("no model")

        result = await ReviewAction().execute(ctx)
        assert result.success is False
        assert "no model" in (result.error or "")
        ctx.resolver.resolve_full.assert_called_once()

    @pytest.mark.asyncio
    @patch(f"{_P}.run_review_with_profile", side_effect=RuntimeError("API down"))
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_review_execution_error(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
    ) -> None:
        mock_get_template.return_value = _mock_template()

        result = await ReviewAction().execute(_make_context())
        assert result.success is False
        assert "API down" in (result.error or "")

    @pytest.mark.asyncio
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_used_up_usage_limit_is_stamped_so_the_run_pauses(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        tmp_path: Path,
    ) -> None:
        """Issue #370: without the stamp the failed review counts as a loop round."""
        mock_get_template.return_value = _mock_template()
        mock_run_review.side_effect = UsageLimitReached(
            "usageLimitExceeded", None, detail="Your workspace is out of credits."
        )

        result = await ReviewAction().execute(_make_context(cwd=str(tmp_path)))

        assert result.success is False
        assert result.metadata[FAILURE_KIND_KEY] == FailureKind.USAGE_LIMIT.value
        assert result.metadata[USAGE_LIMIT_RESETS_AT_KEY] is None
        assert pauses_run(result.metadata)
        assert "out of credits" in (result.error or "")

    @pytest.mark.asyncio
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_another_provider_failure_does_not_pause_the_run(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        tmp_path: Path,
    ) -> None:
        from squadron.providers.errors import ProviderError

        mock_get_template.return_value = _mock_template()
        mock_run_review.side_effect = ProviderError("Codex turn failed: 500")

        result = await ReviewAction().execute(_make_context(cwd=str(tmp_path)))

        assert result.success is False
        assert not pauses_run(result.metadata)


# ---------------------------------------------------------------------------
# Execute — judge enforcement (slice 301)
# ---------------------------------------------------------------------------


def _mock_judge_template(judge: dict[str, object] | None = None) -> ReviewTemplate:
    mock = MagicMock(spec=ReviewTemplate, name="judge.test")
    mock.name = "judge.test"  # Mock's own name= argument sets no attribute
    mock.required_inputs = []
    mock.optional_inputs = []
    mock.judge = judge if judge is not None else {"pass_floor": 75, "concerns_floor": 50}
    mock.is_judge = True
    return mock


class TestJudgeEnforcement:
    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_judge_template_verdict_is_threshold_derived(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
    ) -> None:
        mock_get_template.return_value = _mock_judge_template()
        # Parsed verdict says FAIL, but score is well above pass_floor — score must win.
        mock_run_review.return_value = _make_review_result(Verdict.FAIL, score=90.0)

        result = await ReviewAction().execute(_make_context())
        assert result.verdict == "PASS"
        assert result.provenance == "judge"

    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_judge_template_no_score_yields_unknown(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
    ) -> None:
        mock_get_template.return_value = _mock_judge_template()
        mock_run_review.return_value = _make_review_result(score=None)

        result = await ReviewAction().execute(_make_context())
        assert result.verdict == "UNKNOWN"
        assert result.provenance == "judge"

    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_standard_template_provenance_is_review_verdict_unchanged(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
    ) -> None:
        mock_get_template.return_value = _mock_template()
        mock_run_review.return_value = _make_review_result(Verdict.CONCERNS)

        result = await ReviewAction().execute(_make_context())
        assert result.provenance == "review"
        assert result.verdict == "CONCERNS"

    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_step_level_judge_override_wins_over_template_default(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
    ) -> None:
        # Template default pass_floor=75; step override raises it to 95.
        mock_get_template.return_value = _mock_judge_template({"pass_floor": 75, "concerns_floor": 50})
        mock_run_review.return_value = _make_review_result(score=90.0)

        ctx = _make_context(params={"template": "judge.test", "judge": {"pass_floor": 95}})
        result = await ReviewAction().execute(ctx)
        # 90.0 would PASS under the template default (75) but not under the
        # step override (95) — CONCERNS proves the override was applied.
        assert result.verdict == "CONCERNS"
        assert result.provenance == "judge"

    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_rogue_model_emitted_verdict_is_discarded(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
    ) -> None:
        """302: a judge template's model emits a verdict despite the prompt
        forbidding it. enforce_judge() never reads result.verdict — the
        threshold-derived verdict must win regardless of what was parsed."""
        mock_get_template.return_value = _mock_judge_template()
        # Parsed verdict says FAIL, but score (90) clears pass_floor (75).
        mock_run_review.return_value = _make_review_result(Verdict.FAIL, score=90.0)

        result = await ReviewAction().execute(_make_context())
        assert result.verdict == "PASS"
        assert result.provenance == "judge"

    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.resolve_slice_info")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_template_inputs_resolution_failure_yields_unknown(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_resolve_slice_info: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
    ) -> None:
        """302: a SliceInfo missing arch_file leaves `against` unresolved for
        judge.slice-vs-arch. The required-input KeyError must surface as a
        judge-aware UNKNOWN via execute()'s exception handler, not a silent
        skip.

        Uses the real "judge.slice-vs-arch" template name (not a synthetic
        "judge.test") so this exercises the actual TEMPLATE_INPUTS registry
        entry added in T5 — the empty arch_file, not an unregistered
        template name, must be what causes `against` to stay unresolved.
        run_review_with_profile is mocked to succeed so that, if inputs did
        fully resolve, the test would fail loudly (success=True) instead of
        an unrelated provider error masquerading as this failure mode.
        """
        template = _mock_judge_template()
        template.required_inputs = [
            InputDef(name="input", description=""),
            InputDef(name="against", description=""),
        ]
        mock_get_template.return_value = template
        mock_run_review.return_value = _make_review_result(score=90.0)
        mock_resolve_slice_info.return_value = {
            "index": 302,
            "name": "design-phase-judge-templates",
            "slice_name": "design-phase-judge-templates",
            "design_file": "project-documents/user/slices/302-slice.md",
            "task_files": ["302-tasks.md"],
            "arch_file": "",
        }

        ctx = _make_context(params={"template": "judge.slice-vs-arch", "slice": "302"})
        result = await ReviewAction().execute(ctx)

        assert result.success is False
        assert result.verdict == "UNKNOWN"
        assert result.provenance == "judge"
        mock_run_review.assert_not_called()

    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_malformed_threshold_override_degrades_to_unknown_and_still_persists(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        """Slice 303 F003: a malformed judge threshold override (non-numeric
        pass_floor) must not discard an already-successful review. Before
        the fix, resolve_thresholds's unguarded float() raised before the
        persistence try/except was reached, so no file was written at all."""
        mock_get_template.return_value = _mock_judge_template()
        mock_run_review.return_value = _make_review_result(score=90.0)

        with caplog.at_level("WARNING"):
            result = await ReviewAction().execute(
                _make_context(
                    params={
                        "template": "code",
                        "judge": {"pass_floor": "not-a-number"},
                    }
                )
            )

        assert result.success is True
        assert result.verdict == "UNKNOWN"
        assert result.provenance == "judge"
        mock_save.assert_called_once()
        assert mock_save.call_args.kwargs["verdict_override"] == "UNKNOWN"
        assert any(r.levelno >= 30 for r in caplog.records)

    @pytest.mark.asyncio
    @patch(f"{_P}.run_review_with_profile", side_effect=RuntimeError("provider down"))
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_judge_template_exception_yields_unknown_with_warning_log(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        mock_get_template.return_value = _mock_judge_template()

        with caplog.at_level("WARNING"):
            result = await ReviewAction().execute(_make_context())

        assert result.success is False
        assert result.verdict == "UNKNOWN"
        assert result.provenance == "judge"
        assert any(r.levelno >= 30 for r in caplog.records)

    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_persisted_file_receives_derived_verdict_not_raw_unknown(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
    ) -> None:
        """Judge templates omit a verdict line by design (result.verdict is
        always UNKNOWN), so the persisted file must receive the
        threshold-derived verdict via verdict_override — otherwise a human
        reading the file sees UNKNOWN next to a clearly-passing score."""
        mock_get_template.return_value = _mock_judge_template()
        mock_run_review.return_value = _make_review_result(Verdict.UNKNOWN, score=90.0)

        result = await ReviewAction().execute(_make_context())

        assert result.verdict == "PASS"
        mock_save.assert_called_once()
        assert mock_save.call_args.kwargs["verdict_override"] == "PASS"

    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_non_judge_persistence_receives_no_verdict_override(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
    ) -> None:
        mock_get_template.return_value = _mock_template()
        mock_run_review.return_value = _make_review_result(Verdict.CONCERNS)

        await ReviewAction().execute(_make_context())

        assert mock_save.call_args.kwargs["verdict_override"] is None


# ---------------------------------------------------------------------------
# Execute — metadata
# ---------------------------------------------------------------------------


class TestReviewMetadata:
    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_metadata_fields(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
    ) -> None:
        mock_get_template.return_value = _mock_template()
        mock_run_review.return_value = _make_review_result()

        result = await ReviewAction().execute(_make_context())
        assert result.metadata["model"] == "claude-sonnet-4-20250514"
        assert result.metadata["template"] == "code"
        assert "profile" in result.metadata

    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_substituted_model_metadata_carries_both_ids(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
    ) -> None:
        """Slice 927 D10: metadata["model"] follows the answering model, and
        metadata["requested_model"] is the id the pipeline resolved and asked for."""
        mock_get_template.return_value = _mock_template()
        mock_run_review.return_value = _make_review_result(model="gpt-4.1")

        result = await ReviewAction().execute(_make_context())

        assert result.metadata["model"] == "gpt-4.1"
        assert result.metadata["requested_model"] == "claude-sonnet-4-20250514"


# ---------------------------------------------------------------------------
# Rules wiring — parity with CLI (get_template_rules + language auto-detection)
# ---------------------------------------------------------------------------


class TestReviewActionRulesWiring:
    """The pipeline review action must load template rules and auto-detected
    language rules in the same way `sq review code` does. Guards against the
    divergence that existed before these were routed through load_review_rules.
    """

    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_template_rules_loaded_from_rules_dir(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
        tmp_path: Path,
    ) -> None:
        """`review-code.md` in cwd/.claude/rules is injected into rules_content."""
        rules_dir = tmp_path / ".claude" / "rules"
        rules_dir.mkdir(parents=True)
        (rules_dir / "review-code.md").write_text("Code review principles.")

        mock_get_template.return_value = _mock_template()
        mock_run_review.return_value = _make_review_result()

        ctx = _make_context(
            cwd=str(tmp_path),
            params={"template": "code"},
        )
        await ReviewAction().execute(ctx)

        kwargs = mock_run_review.call_args.kwargs
        rc = kwargs["rules_content"]
        assert rc is not None
        assert "Code review principles." in rc

    @pytest.mark.asyncio
    @patch(f"{_P}.extract_diff_paths", return_value=["src/foo.py"])
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_language_auto_detection_from_diff(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
        mock_diff: MagicMock,
        tmp_path: Path,
    ) -> None:
        """A .py file in the diff triggers python.md auto-detection."""
        rules_dir = tmp_path / ".claude" / "rules"
        rules_dir.mkdir(parents=True)
        (rules_dir / "python.md").write_text("---\npaths: [**/*.py]\n---\nPython auto rules.")

        mock_get_template.return_value = _mock_template()
        mock_run_review.return_value = _make_review_result()

        ctx = _make_context(
            cwd=str(tmp_path),
            params={"template": "code", "diff": "main"},
        )
        # Scope-agnostic test: the fixture's nominal range has no commits
        # behind it, so the empty-scope guard is stubbed out here. Scope
        # refusal has its own tests.
        with (
            patch(f"{_P}.assert_reviewable_scope"),
            patch(f"{_P}.normalize_diff_spec", side_effect=lambda spec, _cwd: spec),
        ):
            await ReviewAction().execute(ctx)

        kwargs = mock_run_review.call_args.kwargs
        rc = kwargs["rules_content"]
        assert rc is not None
        assert "Python auto rules." in rc

    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_explicit_rules_content_preserved_and_combined(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
        tmp_path: Path,
    ) -> None:
        """Explicit rules_content param is preserved alongside template rules."""
        rules_dir = tmp_path / ".claude" / "rules"
        rules_dir.mkdir(parents=True)
        (rules_dir / "review-code.md").write_text("Template code rules.")

        mock_get_template.return_value = _mock_template()
        mock_run_review.return_value = _make_review_result()

        ctx = _make_context(
            cwd=str(tmp_path),
            params={
                "template": "code",
                "rules_content": "Caller-supplied rules.",
            },
        )
        await ReviewAction().execute(ctx)

        kwargs = mock_run_review.call_args.kwargs
        rc = kwargs["rules_content"]
        assert rc is not None
        assert "Template code rules." in rc
        assert "Caller-supplied rules." in rc

    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_no_rules_dir_yields_none_rules_content(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
        tmp_path: Path,
    ) -> None:
        """When no rules_dir resolves, rules_content is None (no crash)."""
        mock_get_template.return_value = _mock_template()
        mock_run_review.return_value = _make_review_result()

        # Force resolve_rules_dir to return None regardless of dev environment
        with patch(f"{_P}.resolve_rules_dir", return_value=(None, RulesSource.NONE)):
            ctx = _make_context(
                cwd=str(tmp_path),
                params={"template": "code"},
            )
            await ReviewAction().execute(ctx)

        kwargs = mock_run_review.call_args.kwargs
        assert kwargs["rules_content"] is None


# ---------------------------------------------------------------------------
# _resolve_slice_inputs regression — registry rewrite
# ---------------------------------------------------------------------------


class TestResolveSliceInputsRegression:
    """Verify _resolve_slice_inputs produces identical inputs after registry rewrite."""

    _SLICE_INFO = {
        "index": 194,
        "name": "loop-step-type",
        "slice_name": "loop-step-type-for-multi-step-bodies",
        "design_file": "project-documents/user/slices/194-slice.md",
        "task_files": ["194-tasks.loop-step-type-for-multi-step-bodies.md"],
        "arch_file": "project-documents/user/architecture/100-arch.md",
    }

    def _make_cf_client(self) -> MagicMock:
        cf = MagicMock()
        cf.list_slices.return_value = []  # unused — we mock resolve_slice_info
        return cf

    @patch(f"{_P}.resolve_slice_info")
    def test_slice_template_populates_input_and_against(self, mock_rsi: MagicMock) -> None:
        mock_rsi.return_value = self._SLICE_INFO
        _, parts = ReviewAction()._resolve_slice_inputs(
            "slice", 194, self._make_cf_client(), {"cwd": "/tmp"}
        )
        [inputs] = parts
        assert inputs["input"] == self._SLICE_INFO["design_file"]
        assert inputs["against"] == self._SLICE_INFO["arch_file"]

    @patch(f"{_P}.resolve_slice_info")
    def test_tasks_template_populates_input_and_against(self, mock_rsi: MagicMock) -> None:
        mock_rsi.return_value = self._SLICE_INFO
        _, parts = ReviewAction()._resolve_slice_inputs(
            "tasks", 194, self._make_cf_client(), {"cwd": "/tmp"}
        )
        [inputs] = parts
        assert inputs["input"] == (f"project-documents/user/tasks/{self._SLICE_INFO['task_files'][0]}")
        assert inputs["against"] == self._SLICE_INFO["design_file"]

    @patch(f"{_P}.resolve_slice_info")
    def test_arch_template_populates_input(self, mock_rsi: MagicMock) -> None:
        mock_rsi.return_value = self._SLICE_INFO
        _, parts = ReviewAction()._resolve_slice_inputs(
            "arch", 194, self._make_cf_client(), {"cwd": "/tmp"}
        )
        [inputs] = parts
        assert inputs["input"] == self._SLICE_INFO["arch_file"]

    @patch("squadron.review.template_inputs.resolve_slice_diff_range")
    @patch(f"{_P}.resolve_slice_info")
    def test_code_template_populates_diff(self, mock_rsi: MagicMock, mock_diff: MagicMock) -> None:
        mock_rsi.return_value = self._SLICE_INFO
        mock_diff.return_value = "abc123...slice-194"
        _, parts = ReviewAction()._resolve_slice_inputs(
            "code", 194, self._make_cf_client(), {"cwd": "/tmp"}
        )
        [inputs] = parts
        assert inputs["diff"] == "abc123...slice-194"

    @patch(f"{_P}.resolve_slice_info")
    def test_unknown_template_inputs_unchanged(self, mock_rsi: MagicMock) -> None:
        mock_rsi.return_value = self._SLICE_INFO
        _, parts = ReviewAction()._resolve_slice_inputs(
            "nonexistent", 194, self._make_cf_client(), {"cwd": "/tmp"}
        )
        assert parts == [{"cwd": "/tmp"}]

    def test_slice_lookup_failure_returns_none(self) -> None:
        cf = self._make_cf_client()
        with patch(f"{_P}.resolve_slice_info", side_effect=ValueError("not found")):
            inputs: dict[str, str] = {"cwd": "/tmp"}
            info, parts = ReviewAction()._resolve_slice_inputs("slice", 999, cf, inputs)
        assert info is None
        assert parts == [{"cwd": "/tmp"}]


# ---------------------------------------------------------------------------
# allowed_tools wiring (slice 265)
# ---------------------------------------------------------------------------


class TestReviewAllowedToolsValidation:
    """A pipeline `review:` step with a bad tool name must fail before any model call."""

    def test_validate_rejects_unknown_tool(self) -> None:
        from squadron.pipeline.models import StepConfig
        from squadron.pipeline.steps.review import ReviewStepType

        step = StepConfig(
            step_type="review",
            name="r",
            config={"template": "code", "allowed_tools": ["read_fil"]},
        )
        errors = ReviewStepType().validate(step)

        assert [e.field for e in errors] == ["allowed_tools"]
        assert "read_fil" in errors[0].message

    def test_validate_accepts_registered_tools(self) -> None:
        from squadron.pipeline.models import StepConfig
        from squadron.pipeline.steps.review import ReviewStepType

        step = StepConfig(
            step_type="review",
            name="r",
            config={"template": "code", "allowed_tools": ["read_file", "grep"]},
        )

        assert ReviewStepType().validate(step) == []

    def test_expand_forwards_allowed_tools_to_action(self) -> None:
        from squadron.pipeline.models import StepConfig
        from squadron.pipeline.steps.review import ReviewStepType

        step = StepConfig(
            step_type="review",
            name="r",
            config={"template": "code", "allowed_tools": ["read_file"]},
        )
        actions = ReviewStepType().expand(step)

        assert actions[0][1]["allowed_tools"] == ["read_file"]

    def test_expand_omits_allowed_tools_when_absent(self) -> None:
        from squadron.pipeline.models import StepConfig
        from squadron.pipeline.steps.review import ReviewStepType

        step = StepConfig(step_type="review", name="r", config={"template": "code"})
        actions = ReviewStepType().expand(step)

        assert "allowed_tools" not in actions[0][1]


class TestReviewAllowedToolsThreading:
    """The resolved tool list must reach run_review_with_profile, not merely be read."""

    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_step_allowed_tools_reaches_run_review_with_profile(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
    ) -> None:
        mock_get_template.return_value = _mock_template()
        mock_run_review.return_value = _make_review_result()

        ctx = _make_context(params={"template": "code", "allowed_tools": ["read_file", "grep"]})
        await ReviewAction().execute(ctx)

        assert mock_run_review.call_args.kwargs["allowed_tools"] == ["read_file", "grep"]

    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_absent_step_allowed_tools_leaves_parameter_none(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
    ) -> None:
        """Regression guard for the `sq review` CLI path, which never sets this parameter."""
        mock_get_template.return_value = _mock_template()
        mock_run_review.return_value = _make_review_result()

        ctx = _make_context()
        await ReviewAction().execute(ctx)

        assert mock_run_review.call_args.kwargs["allowed_tools"] is None

    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_malformed_step_allowed_tools_fails_the_action(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
    ) -> None:
        """A malformed shape raises rather than silently dropping tools (design D3)."""
        mock_get_template.return_value = _mock_template()
        mock_run_review.return_value = _make_review_result()

        ctx = _make_context(params={"template": "code", "allowed_tools": "read_file"})
        result = await ReviewAction().execute(ctx)

        assert result.success is False
        mock_run_review.assert_not_called()


class TestReviewToolTelemetryMetadata:
    """ReviewResult's telemetry reaches ActionResult.metadata (slice 265, task 23)."""

    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_review_result_metadata_carries_tools_given_and_calls_made(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
    ) -> None:
        mock_get_template.return_value = _mock_template()
        review_result = _make_review_result()
        review_result.tools_given = ["read_file", "grep"]
        review_result.tool_calls_made = 5
        mock_run_review.return_value = review_result

        result = await ReviewAction().execute(_make_context())

        assert result.metadata["tools_given"] == ["read_file", "grep"]
        assert result.metadata["tool_calls_made"] == 5

    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_zero_calls_still_reports_tools_given(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
    ) -> None:
        mock_get_template.return_value = _mock_template()
        review_result = _make_review_result()
        review_result.tools_given = ["read_file"]
        review_result.tool_calls_made = 0
        mock_run_review.return_value = review_result

        result = await ReviewAction().execute(_make_context())

        assert result.metadata["tools_given"] == ["read_file"]
        assert result.metadata["tool_calls_made"] == 0

    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_review_result_metadata_omits_tools_keys_when_no_tools_configured(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
    ) -> None:
        mock_get_template.return_value = _mock_template()
        mock_run_review.return_value = _make_review_result()

        result = await ReviewAction().execute(_make_context())

        assert "tools_given" not in result.metadata
        assert "tool_calls_made" not in result.metadata


# ---------------------------------------------------------------------------
# Slice 917 Part 4: a provider failure leaves an artifact (#84)
# ---------------------------------------------------------------------------

_PROVIDER_FAILURE = (
    "Model returned an empty final turn (finish_reason='length', "
    "reasoning_chars=1200); no response to deliver."
)


class TestProviderFailureArtifact:
    """For a pipeline run the artifact is the whole durable record.

    The step still fails; what changes is that the failure is written down.
    """

    @pytest.mark.asyncio
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_failure_artifact_written_and_step_still_fails(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        tmp_path: Path,
    ) -> None:
        from squadron.providers.errors import ProviderError

        reviews = tmp_path / "project-documents/user/reviews"
        reviews.mkdir(parents=True)
        prior = reviews / "0-review.code.review-step.md"
        prior.write_text("---\nverdict: PASS\n---\n\nA previous, passing run.\n")

        mock_get_template.return_value = _mock_template()
        mock_run_review.side_effect = ProviderError(_PROVIDER_FAILURE, tool_calls_made=0)

        ctx = _make_context(cwd=str(tmp_path))
        result = await ReviewAction().execute(ctx)

        assert result.success is False
        written = prior.read_text()
        assert "## Provider Failure" in written
        assert f"verdict: {Verdict.UNKNOWN.value}" in written
        assert "finish_reason='length'" in written
        assert "runId: run-12345678" in written
        archived = list((reviews / "archive").glob("*.md"))
        assert len(archived) == 1
        assert "A previous, passing run." in archived[0].read_text()

    @pytest.mark.asyncio
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_slice_less_step_names_the_artifact_from_the_step(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        tmp_path: Path,
    ) -> None:
        """A review step with no slice param is a reachable branch.

        It must not fabricate a slice, and must not silently write nothing.
        """
        from squadron.providers.errors import ProviderError

        reviews = tmp_path / "project-documents/user/reviews"
        reviews.mkdir(parents=True)

        mock_get_template.return_value = _mock_template()
        mock_run_review.side_effect = ProviderError(_PROVIDER_FAILURE)

        ctx = _make_context(
            cwd=str(tmp_path),
            params={"template": "code"},
            step_name="nightly-audit",
            step_index=3,
        )
        result = await ReviewAction().execute(ctx)

        assert result.success is False
        written = reviews / "3-review.code.nightly-audit.md"
        assert written.exists()
        body = written.read_text()
        assert "## Provider Failure" in body
        assert "slice 0" not in body


class TestReviewUsageRecord:
    """Slice 175 D4, D5: a pipeline review records what its artifact shows."""

    @pytest.mark.asyncio
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_review_record_matches_review_result(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        tmp_path: Path,
    ) -> None:
        from squadron.core.usage import CostBasis, TokenUsage, UsageRecord
        from squadron.providers.base import USAGE_KEY

        review = _make_review_result()
        review.turns = 3
        review.usage = TokenUsage(prompt=900, cached=500, cache_write=100, completion=40)
        review.cost_usd, review.cost_basis = 0.12, CostBasis.PROVIDER
        review.duration_seconds = 21.0
        mock_get_template.return_value = _mock_template()
        mock_run_review.return_value = review

        result = await ReviewAction().execute(_make_context(cwd=str(tmp_path)))

        record = UsageRecord.from_dict(result.metadata[USAGE_KEY])  # type: ignore[arg-type]
        assert record.usage == review.usage
        assert (record.cost_usd, record.cost_basis) == (0.12, CostBasis.PROVIDER)
        assert record.duration_seconds == 21.0

    @pytest.mark.asyncio
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_failed_review_records_error_telemetry_and_logs(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        tmp_path: Path,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        from squadron.core.usage import RunTelemetry, TokenUsage, UsageRecord
        from squadron.providers.base import USAGE_KEY
        from squadron.providers.errors import ProviderError

        raised = ProviderError(_PROVIDER_FAILURE)
        raised.telemetry = RunTelemetry(turns=2, usage=TokenUsage(prompt=60, completion=6))
        raised.duration_seconds = 9.25
        (tmp_path / "project-documents/user/reviews").mkdir(parents=True)
        mock_get_template.return_value = _mock_template()
        mock_run_review.side_effect = raised

        with caplog.at_level(logging.ERROR, logger=_P):
            result = await ReviewAction().execute(_make_context(cwd=str(tmp_path)))

        assert result.success is False
        record = UsageRecord.from_dict(result.metadata[USAGE_KEY])  # type: ignore[arg-type]
        assert record.duration_seconds == 9.25
        assert record.usage == TokenUsage(prompt=60, completion=6)
        assert any(r.levelno == logging.ERROR for r in caplog.records)

    @pytest.mark.asyncio
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_review_result_stamps_the_effort_sent(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        tmp_path: Path,
    ) -> None:
        from squadron.pipeline.usage_capture import EFFORT_SENT_KEY

        review = _make_review_result()
        review.effort = Effort.high
        mock_get_template.return_value = _mock_template()
        mock_run_review.return_value = review

        result = await ReviewAction().execute(_make_context(cwd=str(tmp_path)))

        assert result.metadata[EFFORT_SENT_KEY] == "high"

    @pytest.mark.asyncio
    @patch(f"{_P}.effort_sent_by_profile", return_value=Effort.xhigh)
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_failed_review_without_telemetry_stamps_the_effort_sent(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_effort: MagicMock,
        tmp_path: Path,
    ) -> None:
        from squadron.pipeline.usage_capture import EFFORT_SENT_KEY
        from squadron.providers.base import USAGE_KEY
        from squadron.providers.errors import ProviderError

        (tmp_path / "project-documents/user/reviews").mkdir(parents=True)
        mock_get_template.return_value = _mock_template()
        mock_run_review.side_effect = ProviderError(_PROVIDER_FAILURE)

        result = await ReviewAction().execute(_make_context(cwd=str(tmp_path)))

        assert result.success is False
        assert USAGE_KEY not in result.metadata
        assert result.metadata[EFFORT_SENT_KEY] == "xhigh"

    @pytest.mark.asyncio
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_missing_capture_is_a_clear_error(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
    ) -> None:
        mock_get_template.return_value = _mock_template()
        mock_run_review.return_value = _make_review_result()

        result = await ReviewAction().execute(_make_context(usage_capture=None))

        assert result.success is False
        assert result.error is not None and "usage capture" in result.error


class TestUnknownAliasBackstop:
    """#175: a model that only appears at run time must not overwrite an existing review."""

    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result")
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_unknown_alias_leaves_existing_review_untouched(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
        tmp_path: Path,
    ) -> None:
        mock_get_template.return_value = _mock_template()
        existing = tmp_path / "100-review.slice.foo.md"
        existing.write_text("original review\n")

        ctx = _make_context(
            params={"template": "code", "model": "glm-flash-low."},
            resolver=ModelResolver(),
            cwd=str(tmp_path),
        )
        result = await ReviewAction().execute(ctx)

        assert result.success is False
        assert "unknown model alias 'glm-flash-low.'" in (result.error or "")
        mock_run_review.assert_not_called()
        mock_save.assert_not_called()
        assert existing.read_text() == "original review\n"
        assert sorted(os.listdir(tmp_path)) == [existing.name]


class TestReviewProfileCascade:
    """The pipeline review step resolves its profile exactly as `sq review` does (#184)."""

    @staticmethod
    async def _run(
        params: dict[str, object],
        template_profile: str | None,
        config_profile: str | None,
        monkeypatch: pytest.MonkeyPatch,
    ) -> tuple[ActionContext, str]:
        template = _mock_template()
        template.profile = template_profile

        def fake_get_config(key: str) -> str | None:
            return config_profile if key == "default_review_profile" else None

        monkeypatch.setattr("squadron.review.profile_resolution.get_config", fake_get_config)
        ctx = _make_context(params={"template": "code", **params})
        ctx.resolver.resolve_full.return_value = ResolvedModel("sonnet", None)
        with (
            patch(f"{_P}.get_template", return_value=template),
            patch(f"{_P}.load_all_templates"),
            patch(f"{_P}.run_review_with_profile", return_value=_make_review_result()),
            patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md")),
        ):
            result = await ReviewAction().execute(ctx)
        return ctx, str(result.metadata["profile"])

    @pytest.mark.asyncio
    async def test_template_profile_used_without_param(self, monkeypatch: pytest.MonkeyPatch) -> None:
        ctx, profile = await self._run({}, "openrouter", "local", monkeypatch)
        assert profile == "openrouter"
        assert ctx.resolver.resolve_full.call_args.kwargs["profile_source"] is True

    @pytest.mark.asyncio
    async def test_config_profile_used_when_template_has_none(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        ctx, profile = await self._run({}, None, "local", monkeypatch)
        assert profile == "local"
        assert ctx.resolver.resolve_full.call_args.kwargs["profile_source"] is True

    @pytest.mark.asyncio
    async def test_sdk_when_nothing_configured(self, monkeypatch: pytest.MonkeyPatch) -> None:
        ctx, profile = await self._run({}, None, None, monkeypatch)
        assert profile == ProfileName.SDK
        assert ctx.resolver.resolve_full.call_args.kwargs["profile_source"] is False

    @pytest.mark.asyncio
    async def test_explicit_param_wins(self, monkeypatch: pytest.MonkeyPatch) -> None:
        ctx, profile = await self._run({"profile": "openai"}, "openrouter", "local", monkeypatch)
        assert profile == "openai"
        assert ctx.resolver.resolve_full.call_args.kwargs["profile_source"] is True


class TestReviewToolIsolation:
    """`allowed_tools: []` on a review step refuses a provider that brings its own tools (#306)."""

    @pytest.mark.asyncio
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_provider_that_cannot_drop_its_tools_fails_before_the_model_call(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
    ) -> None:
        mock_get_template.return_value = _mock_template()
        provider = MagicMock()
        provider.capabilities = ProviderCapabilities(can_read_files=True, honors_empty_tools=False)
        ctx = _make_context(params={"template": "code", "allowed_tools": [], "profile": "sdk"})

        with patch("squadron.pipeline.actions.tool_support.get_provider", return_value=provider):
            result = await ReviewAction().execute(ctx)

        assert result.success is False
        assert result.metadata[FAILURE_KIND_KEY] == FailureKind.TOOL_ISOLATION.value
        assert "cannot run with none" in (result.error or "")
        mock_run_review.assert_not_called()

    @pytest.mark.asyncio
    @patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
    @patch(f"{_P}.run_review_with_profile")
    @patch(f"{_P}.get_template")
    @patch(f"{_P}.load_all_templates")
    async def test_provider_that_honors_an_empty_tool_list_runs_the_review(
        self,
        mock_load: MagicMock,
        mock_get_template: MagicMock,
        mock_run_review: MagicMock,
        mock_save: MagicMock,
    ) -> None:
        mock_get_template.return_value = _mock_template()
        mock_run_review.return_value = _make_review_result()
        provider = MagicMock()
        provider.capabilities = ProviderCapabilities(can_read_files=True, honors_empty_tools=True)
        ctx = _make_context(params={"template": "code", "allowed_tools": [], "profile": "sdk"})

        with patch("squadron.pipeline.actions.tool_support.get_provider", return_value=provider):
            result = await ReviewAction().execute(ctx)

        assert result.success is True
        mock_run_review.assert_awaited_once()


@pytest.mark.parametrize(
    ("params", "ruling"),
    [
        ({PARENT_CONFLICT_RULING: "The parent wins."}, "The parent wins."),
        ({PARENT_CONFLICT_RULING: ""}, None),
        ({}, None),
    ],
    ids=["ruling", "empty", "absent"],
)
@pytest.mark.asyncio
@patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
@patch(f"{_P}.run_review_with_profile")
@patch(f"{_P}.get_template")
@patch(f"{_P}.load_all_templates")
async def test_the_review_call_gets_the_parent_conflict_ruling(
    mock_load: MagicMock,
    mock_get_template: MagicMock,
    mock_run_review: MagicMock,
    mock_save: MagicMock,
    params: dict[str, object],
    ruling: str | None,
) -> None:
    mock_get_template.return_value = _mock_template()
    mock_run_review.return_value = _make_review_result()

    await ReviewAction().execute(_make_context(params={"template": "code", **params}))

    assert mock_run_review.await_args is not None
    assert mock_run_review.await_args.kwargs["ruling"] == ruling


@pytest.mark.asyncio
@patch(f"{_P}.save_review_result", return_value=Path("/tmp/reviews/review.md"))
@patch(f"{_P}.run_review_with_profile")
@patch(f"{_P}.get_template")
@patch(f"{_P}.load_all_templates")
async def test_a_tool_group_reaches_the_review_provider_as_concrete_names(
    mock_load: MagicMock,
    mock_get_template: MagicMock,
    mock_run_review: MagicMock,
    mock_save: MagicMock,
) -> None:
    mock_get_template.return_value = _mock_template()
    mock_run_review.return_value = _make_review_result()
    ctx = _make_context(params={"template": "code", "allowed_tools": ["read"]})

    result = await ReviewAction().execute(ctx)

    assert result.success is True
    assert mock_run_review.call_args.kwargs["allowed_tools"] == ["read_file", "list_files", "grep"]
