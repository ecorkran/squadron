"""Tests for the review CLI subcommand."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.integrations.context_forge import (
    ContextForgeError,
    ContextForgeNotAvailable,
)
from squadron.review.models import (
    ReviewFinding,
    ReviewResult,
    Severity,
    Verdict,
)


@pytest.fixture
def cli_runner() -> CliRunner:
    return CliRunner()


@pytest.fixture
def main_branch_repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A committed repo on ``main``, made the cwd, for ``--diff main`` reviews.

    ``--diff`` is validated against real refs in the cwd's repo; without this the
    tests depend on the surrounding checkout happening to have a local ``main``.
    """
    repo = tmp_path / "repo"
    repo.mkdir()
    for args in (["init", "-b", "main"], ["commit", "--allow-empty", "-m", "init"]):
        subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)
    monkeypatch.chdir(repo)
    return repo


@pytest.fixture
def mock_review_result() -> ReviewResult:
    return ReviewResult(
        verdict=Verdict.CONCERNS,
        findings=[
            ReviewFinding(
                severity=Severity.CONCERN,
                title="Missing validation",
                description="Input not validated.",
            ),
            ReviewFinding(
                severity=Severity.PASS,
                title="Clean structure",
                description="Good layout.",
            ),
        ],
        raw_output="## Summary\nCONCERNS\n...",
        template_name="arch",
        input_files={"input": "a.md", "against": "b.md"},
    )


@pytest.fixture
def patch_run_review(mock_review_result: ReviewResult):  # type: ignore[no-untyped-def]
    """Patch run_review to return mock result without SDK calls."""
    with patch(
        "squadron.cli.commands.review.run_review_with_profile",
        new_callable=AsyncMock,
        return_value=mock_review_result,
    ) as mock:
        yield mock


@pytest.fixture(autouse=True)
def allow_any_scope():  # type: ignore[no-untyped-def]
    """Neutralize the empty-scope guard for tests that are not about scope.

    These tests invoke the CLI with no cwd isolation, so ``--diff main`` runs
    against whatever the working checkout happens to contain — and once this
    slice merged, ``main...HEAD`` there is legitimately empty. Scope refusal has
    dedicated coverage in ``tests/cli/test_review_empty_scope.py``; here it is
    ambient state that would otherwise make results depend on the checkout.
    """
    with patch("squadron.cli.commands.review.assert_reviewable_scope"):
        yield


@pytest.fixture(autouse=True)
def single_reviewer_code_default():  # type: ignore[no-untyped-def]
    """Keep ``sq review code`` with no ``--model`` on a single reviewer.

    These tests mock the single-model review call. On a diff the command defaults to the
    line-pass recipe, which that mock does not reach; the default itself is covered in
    ``tests/cli/test_review_recipe.py``.
    """
    with patch("squadron.cli.commands.review.CODE_DIFF_REVIEW_MODEL", "haiku-xhigh"):
        yield


class TestReviewSlice:
    """Test review slice command."""

    def test_with_required_args(
        self,
        cli_runner: CliRunner,
        patch_run_review: AsyncMock,
        doc_files: tuple[str, str],
    ) -> None:
        input_doc, against_doc = doc_files
        result = cli_runner.invoke(app, ["review", "slice", input_doc, "--against", against_doc])
        assert result.exit_code == 0
        assert "CONCERNS" in result.output

    def test_missing_against_arg(self, cli_runner: CliRunner) -> None:
        result = cli_runner.invoke(app, ["review", "slice", "slice.md"])
        assert result.exit_code != 0


class TestReviewTasks:
    """Test review tasks command."""

    def test_with_required_args(
        self,
        cli_runner: CliRunner,
        patch_run_review: AsyncMock,
        doc_files: tuple[str, str],
    ) -> None:
        # Update mock to return tasks template name
        patch_run_review.return_value = ReviewResult(
            verdict=Verdict.PASS,
            findings=[],
            raw_output="## Summary\nPASS\n",
            template_name="tasks",
            input_files={"input": "t.md", "against": "s.md"},
        )
        input_doc, against_doc = doc_files
        result = cli_runner.invoke(app, ["review", "tasks", input_doc, "--against", against_doc])
        assert result.exit_code == 0

    def test_missing_against_arg(self, cli_runner: CliRunner) -> None:
        result = cli_runner.invoke(app, ["review", "tasks", "tasks.md"])
        assert result.exit_code != 0


class TestReviewCode:
    """Test review code command."""

    def test_with_no_args_and_no_scope_errors(
        self,
        cli_runner: CliRunner,
        patch_run_review: AsyncMock,
    ) -> None:
        """No slice number, --diff, or --files → exit 1, no review executed."""
        result = cli_runner.invoke(app, ["review", "code"])
        assert result.exit_code == 1
        patch_run_review.assert_not_called()

    def test_malformed_slice_number_errors(
        self,
        cli_runner: CliRunner,
        patch_run_review: AsyncMock,
    ) -> None:
        """Non-digit slice argument with no --diff/--files → exit 1, no review executed."""
        result = cli_runner.invoke(app, ["review", "code", "abc"])
        assert result.exit_code == 1
        assert "not numeric" in result.output
        patch_run_review.assert_not_called()

    def test_with_files_flag(
        self,
        cli_runner: CliRunner,
        patch_run_review: AsyncMock,
    ) -> None:
        patch_run_review.return_value = ReviewResult(
            verdict=Verdict.PASS,
            findings=[],
            raw_output="## Summary\nPASS\n",
            template_name="code",
            input_files={"cwd": ".", "files": "src/**/*.py"},
        )
        result = cli_runner.invoke(app, ["review", "code", "--files", "src/**/*.py"])
        assert result.exit_code == 0

    @pytest.mark.usefixtures("main_branch_repo")
    def test_with_diff_flag(
        self,
        cli_runner: CliRunner,
        patch_run_review: AsyncMock,
    ) -> None:
        patch_run_review.return_value = ReviewResult(
            verdict=Verdict.PASS,
            findings=[],
            raw_output="## Summary\nPASS\n",
            template_name="code",
            input_files={"cwd": ".", "diff": "main"},
        )
        result = cli_runner.invoke(app, ["review", "code", "--diff", "main"])
        assert result.exit_code == 0


class TestReviewList:
    """Test review list command."""

    def test_lists_all_templates(self, cli_runner: CliRunner) -> None:
        result = cli_runner.invoke(app, ["review", "list"])
        assert result.exit_code == 0
        assert "slice" in result.output
        assert "tasks" in result.output
        assert "code" in result.output


class TestOutputModes:
    """Test --output modes."""

    def test_json_output(
        self,
        cli_runner: CliRunner,
        patch_run_review: AsyncMock,
        doc_files: tuple[str, str],
    ) -> None:
        input_doc, against_doc = doc_files
        result = cli_runner.invoke(
            app,
            ["review", "slice", input_doc, "--against", against_doc, "--output", "json"],
        )
        assert result.exit_code == 0
        # stdout, not output: operator warnings go to stderr precisely so that
        # --output json stays machine-parseable.
        data = json.loads(result.stdout)
        assert data["verdict"] == "CONCERNS"
        assert len(data["findings"]) == 2
        assert "template_name" in data

    def test_file_output(
        self,
        cli_runner: CliRunner,
        patch_run_review: AsyncMock,
        tmp_path: Path,
        doc_files: tuple[str, str],
    ) -> None:
        input_doc, against_doc = doc_files
        out_file = tmp_path / "result.json"
        result = cli_runner.invoke(
            app,
            [
                "review",
                "slice",
                input_doc,
                "--against",
                against_doc,
                "--output",
                "file",
                "--output-path",
                str(out_file),
            ],
        )
        assert result.exit_code == 0
        assert out_file.exists()
        data = json.loads(out_file.read_text())
        assert data["verdict"] == "CONCERNS"


class TestErrorCases:
    """Test error handling in review commands."""

    def test_fail_verdict_exits_with_code_2(
        self,
        cli_runner: CliRunner,
        patch_run_review: AsyncMock,
        doc_files: tuple[str, str],
    ) -> None:
        patch_run_review.return_value = ReviewResult(
            verdict=Verdict.FAIL,
            findings=[
                ReviewFinding(
                    severity=Severity.FAIL,
                    title="Critical",
                    description="Bad.",
                ),
            ],
            raw_output="## Summary\nFAIL\n",
            template_name="arch",
            input_files={"input": "a.md", "against": "b.md"},
        )
        input_doc, against_doc = doc_files
        result = cli_runner.invoke(app, ["review", "slice", input_doc, "--against", against_doc])
        assert result.exit_code == 2


class TestInputFileGuard:
    """input/against must name real files — issue #18.

    A nonexistent path must fail before the model is called; previously the
    review proceeded with the document silently absent from the prompt and
    the model fabricated a verdict.
    """

    def test_nonexistent_input_errors_before_review(
        self,
        cli_runner: CliRunner,
        patch_run_review: AsyncMock,
        doc_files: tuple[str, str],
        tmp_path: Path,
    ) -> None:
        _, against_doc = doc_files
        missing = str(tmp_path / "never-written.md")
        result = cli_runner.invoke(app, ["review", "tasks", missing, "--against", against_doc])
        assert result.exit_code == 1
        assert "file not found" in result.output
        # Rich wraps the path at the terminal width, possibly inside the filename.
        assert "never-written.md" in result.output.replace("\n", "")
        patch_run_review.assert_not_called()

    def test_nonexistent_against_errors_before_review(
        self,
        cli_runner: CliRunner,
        patch_run_review: AsyncMock,
        doc_files: tuple[str, str],
        tmp_path: Path,
    ) -> None:
        input_doc, _ = doc_files
        missing = str(tmp_path / "deleted-design.md")
        result = cli_runner.invoke(app, ["review", "slice", input_doc, "--against", missing])
        assert result.exit_code == 1
        assert "file not found" in result.output
        patch_run_review.assert_not_called()

    def test_nonexistent_arch_input_errors_before_review(
        self,
        cli_runner: CliRunner,
        patch_run_review: AsyncMock,
        tmp_path: Path,
    ) -> None:
        missing = str(tmp_path / "no-arch.md")
        result = cli_runner.invoke(app, ["review", "arch", missing, "--no-save"])
        assert result.exit_code == 1
        assert "file not found" in result.output
        patch_run_review.assert_not_called()


class TestRulesWiring:
    """T13: Tests for language rules auto-detection and template rules wiring."""

    @pytest.mark.usefixtures("main_branch_repo")
    def test_review_code_no_rules_flag_suppresses_injection(
        self,
        cli_runner: CliRunner,
        patch_run_review: AsyncMock,
        tmp_path: Path,
    ) -> None:
        """--no-rules suppresses all rule injection."""
        rules_dir = tmp_path / "rules"
        rules_dir.mkdir()
        (rules_dir / "python.md").write_text("Python rules content.")

        with patch("squadron.cli.commands.review.get_config", return_value=None):
            result = cli_runner.invoke(
                app,
                [
                    "review",
                    "code",
                    "--no-rules",
                    "--rules-dir",
                    str(rules_dir),
                    "--diff",
                    "main",
                ],
            )
        assert result.exit_code == 0
        call_kwargs = patch_run_review.call_args.kwargs
        assert call_kwargs["rules_content"] is None

    def test_review_slice_template_rules_injected(
        self,
        cli_runner: CliRunner,
        patch_run_review: AsyncMock,
        tmp_path: Path,
        doc_files: tuple[str, str],
    ) -> None:
        """rules/review-slice.md present → injected into slice review."""
        rules_dir = tmp_path / "rules"
        rules_dir.mkdir()
        (rules_dir / "review-slice.md").write_text("Slice-specific review guidance.")

        input_doc, against_doc = doc_files
        result = cli_runner.invoke(
            app,
            [
                "review",
                "slice",
                input_doc,
                "--against",
                against_doc,
                "--rules-dir",
                str(rules_dir),
            ],
        )
        assert result.exit_code == 0
        call_kwargs = patch_run_review.call_args.kwargs
        assert call_kwargs["rules_content"] is not None
        assert "Slice-specific review guidance." in call_kwargs["rules_content"]

    @pytest.mark.usefixtures("main_branch_repo")
    def test_review_code_explicit_and_auto_combined(
        self,
        cli_runner: CliRunner,
        patch_run_review: AsyncMock,
        tmp_path: Path,
    ) -> None:
        """--rules custom.md + auto-detected rules both present in rules_content."""
        rules_dir = tmp_path / "rules"
        rules_dir.mkdir()
        (rules_dir / "python.md").write_text("---\npaths: [**/*.py]\n---\nPython auto rules.")
        explicit_rules = tmp_path / "custom.md"
        explicit_rules.write_text("Explicit custom rules.")

        # Patch git diff to return a .py file
        with patch(
            "squadron.cli.commands.review.extract_diff_paths",
            return_value=["src/foo.py"],
        ):
            result = cli_runner.invoke(
                app,
                [
                    "review",
                    "code",
                    "--rules",
                    str(explicit_rules),
                    "--rules-dir",
                    str(rules_dir),
                    "--diff",
                    "main",
                ],
            )
        assert result.exit_code == 0
        call_kwargs = patch_run_review.call_args.kwargs
        rc = call_kwargs["rules_content"]
        assert rc is not None
        assert "Explicit custom rules." in rc
        assert "Python auto rules." in rc

    @pytest.mark.usefixtures("main_branch_repo")
    def test_review_code_template_rules_not_duplicated(
        self,
        cli_runner: CliRunner,
        patch_run_review: AsyncMock,
        tmp_path: Path,
    ) -> None:
        """review-code.md template rules appear exactly once (issue #24).

        review_code() fully assembles rules_content itself (template rules +
        auto-detection), then must not also pass rules_dir through to
        _run_review_command — that would make it redundantly re-prepend
        template rules onto content that already has them.
        """
        rules_dir = tmp_path / "rules"
        rules_dir.mkdir()
        (rules_dir / "review-code.md").write_text("Code review template rules.")

        result = cli_runner.invoke(
            app,
            [
                "review",
                "code",
                "--rules-dir",
                str(rules_dir),
                "--diff",
                "main",
            ],
        )
        assert result.exit_code == 0
        call_kwargs = patch_run_review.call_args.kwargs
        rc = call_kwargs["rules_content"]
        assert rc is not None
        assert rc.count("Code review template rules.") == 1


class TestContextForgeErrors:
    """Test error handling when CF is unavailable or fails."""

    def test_review_slice_cf_not_available(self, cli_runner: CliRunner) -> None:
        with patch("squadron.cli.commands.review.ContextForgeClient") as mock_cls:
            mock_cls.return_value.list_slices.side_effect = ContextForgeNotAvailable("cf not found")
            result = cli_runner.invoke(app, ["review", "slice", "122"])
            assert result.exit_code == 1
            assert "not installed" in result.output

    def test_review_slice_cf_error(self, cli_runner: CliRunner) -> None:
        with patch("squadron.cli.commands.review.ContextForgeClient") as mock_cls:
            mock_cls.return_value.list_slices.side_effect = ContextForgeError("connection refused")
            result = cli_runner.invoke(app, ["review", "slice", "122"])
            assert result.exit_code == 1
            assert "connection refused" in result.output

    def test_review_tasks_cf_not_available(self, cli_runner: CliRunner) -> None:
        with patch("squadron.cli.commands.review.ContextForgeClient") as mock_cls:
            mock_cls.return_value.list_slices.side_effect = ContextForgeNotAvailable("cf not found")
            result = cli_runner.invoke(app, ["review", "tasks", "122"])
            assert result.exit_code == 1
            assert "not installed" in result.output


class TestScopedDiff:
    """T12: Tests for scoped diff resolution in review_code()."""

    def test_slice_number_calls_resolve_diff(
        self,
        cli_runner: CliRunner,
        patch_run_review: AsyncMock,
    ) -> None:
        """review code 122 → resolve_slice_diff_range called."""
        mock_slice_info = {
            "index": 122,
            "name": "test",
            "slice_name": "test",
            "design_file": "slice.md",
            "task_files": [],
            "arch_file": "arch.md",
        }
        with (
            patch(
                "squadron.cli.commands.review._resolve_slice_number",
                return_value=mock_slice_info,
            ),
            patch(
                "squadron.cli.commands.review.resolve_slice_diff_range",
                return_value="abc123...122-slice.foo",
            ) as mock_resolve,
            # This test is about range resolution, not scope: the fabricated
            # range has no real commits behind it, so the empty-scope guard
            # would refuse it before the assertion could run.
            patch("squadron.cli.commands.review.assert_reviewable_scope"),
        ):
            result = cli_runner.invoke(app, ["review", "code", "122", "--no-save"])
        assert result.exit_code == 0
        mock_resolve.assert_called_once()
        assert mock_resolve.call_args[0][0] == 122

    def test_explicit_diff_overrides_resolution(
        self,
        cli_runner: CliRunner,
        patch_run_review: AsyncMock,
    ) -> None:
        """review code 122 --diff HEAD~3 → explicit diff used, no resolution."""
        mock_slice_info = {
            "index": 122,
            "name": "test",
            "slice_name": "test",
            "design_file": "slice.md",
            "task_files": [],
            "arch_file": "arch.md",
        }
        with (
            patch(
                "squadron.cli.commands.review._resolve_slice_number",
                return_value=mock_slice_info,
            ),
            patch(
                "squadron.cli.commands.review.resolve_slice_diff_range",
            ) as mock_resolve,
        ):
            result = cli_runner.invoke(app, ["review", "code", "122", "--diff", "HEAD~3", "--no-save"])
        assert result.exit_code == 0
        mock_resolve.assert_not_called()
        # Verify the diff passed to review is HEAD~3
        call_kwargs = patch_run_review.call_args
        inputs = call_kwargs[0][1] if call_kwargs[0] else call_kwargs[1].get("inputs")
        if inputs is None:
            inputs = call_kwargs[0][1]
        # Normalized: a bare ref supplied alongside a slice number still needs
        # merge-base semantics (issue #89). resolve_slice_diff_range is still
        # not called — the explicit --diff wins, it is just normalized first.
        assert inputs.get("diff") == "HEAD~3...HEAD"

    def test_no_slice_number_no_resolution(
        self,
        cli_runner: CliRunner,
        patch_run_review: AsyncMock,
    ) -> None:
        """review code (no slice number, --files provided) → resolve not called."""
        patch_run_review.return_value = ReviewResult(
            verdict=Verdict.PASS,
            findings=[],
            raw_output="## Summary\nPASS\n",
            template_name="code",
            input_files={"cwd": ".", "files": "src/**/*.py"},
        )
        with patch(
            "squadron.cli.commands.review.resolve_slice_diff_range",
        ) as mock_resolve:
            result = cli_runner.invoke(app, ["review", "code", "--files", "src/**/*.py"])
        assert result.exit_code == 0
        mock_resolve.assert_not_called()


class TestUnsavedReviewExitCode:
    """A review that could not be written must never report success.

    The archive guard (slice 306 Part D) refuses to overwrite a review whose
    prior content it could not preserve. The refusal is printed rather than
    raised, so the displayed review is not lost — but downstream readers gate
    on the *file*, and exiting 0 with no file on disk is a silent failure.
    """

    @pytest.fixture
    def slice_info(self) -> dict[str, object]:
        return {
            "index": 122,
            "name": "test",
            "slice_name": "test",
            "design_file": "slice.md",
            "task_files": [],
            "arch_file": "arch.md",
            "project": "squadron",
        }

    def test_save_failure_exits_one(
        self,
        cli_runner: CliRunner,
        patch_run_review: AsyncMock,
        slice_info: dict[str, object],
    ) -> None:
        patch_run_review.return_value = ReviewResult(
            verdict=Verdict.PASS,
            findings=[],
            raw_output="## Summary\nPASS\n",
            template_name="code",
            input_files={"cwd": "."},
        )
        with (
            patch("squadron.cli.commands.review._resolve_slice_number", return_value=slice_info),
            patch("squadron.cli.commands.review.resolve_slice_diff_range", return_value="main...HEAD"),
            patch(
                "squadron.cli.commands.review.save_review_result",
                side_effect=OSError("could not archive the prior review"),
            ),
        ):
            result = cli_runner.invoke(app, ["review", "code", "122"])

        assert result.exit_code == 1, result.output
        assert "Review not saved" in result.output
        assert "could not archive the prior review" in result.output

    def test_a_fail_verdict_keeps_its_own_exit_code(
        self,
        cli_runner: CliRunner,
        patch_run_review: AsyncMock,
        slice_info: dict[str, object],
    ) -> None:
        """FAIL stays 2 — the more specific signal wins, and both are non-zero."""
        patch_run_review.return_value = ReviewResult(
            verdict=Verdict.FAIL,
            findings=[],
            raw_output="## Summary\nFAIL\n",
            template_name="code",
            input_files={"cwd": "."},
        )
        with (
            patch("squadron.cli.commands.review._resolve_slice_number", return_value=slice_info),
            patch("squadron.cli.commands.review.resolve_slice_diff_range", return_value="main...HEAD"),
            patch(
                "squadron.cli.commands.review.save_review_result",
                side_effect=OSError("could not archive the prior review"),
            ),
        ):
            result = cli_runner.invoke(app, ["review", "code", "122"])

        assert result.exit_code == 2, result.output

    def test_a_successful_save_still_exits_zero(
        self,
        cli_runner: CliRunner,
        patch_run_review: AsyncMock,
        slice_info: dict[str, object],
        tmp_path: Path,
    ) -> None:
        patch_run_review.return_value = ReviewResult(
            verdict=Verdict.PASS,
            findings=[],
            raw_output="## Summary\nPASS\n",
            template_name="code",
            input_files={"cwd": "."},
        )
        with (
            patch("squadron.cli.commands.review._resolve_slice_number", return_value=slice_info),
            patch("squadron.cli.commands.review.resolve_slice_diff_range", return_value="main...HEAD"),
            patch(
                "squadron.cli.commands.review.save_review_result",
                return_value=tmp_path / "122-review.code.foo.md",
            ),
        ):
            result = cli_runner.invoke(app, ["review", "code", "122"])

        assert result.exit_code == 0, result.output
        assert "Saved review to" in result.output


# ---------------------------------------------------------------------------
# Slice 917 Part 4: a provider failure leaves an artifact (#84)
# ---------------------------------------------------------------------------

_PROVIDER_FAILURE = (
    "Model returned an empty final turn (finish_reason='length', "
    "reasoning_chars=1200); no response to deliver."
)


def _slice_info_for(tmp_path: Path, index: int = 917) -> dict[str, object]:
    design = tmp_path / "design.md"
    design.write_text("# Design\n")
    return {
        "index": index,
        "name": "review-artifact-integrity",
        "slice_name": "review-artifact-integrity",
        "design_file": str(design),
        "task_files": [],
        "arch_file": str(design),
        "project": "squadron",
    }


class TestProviderFailureArtifact:
    """A provider that delivers nothing must still leave a record.

    Before this, the CLI printed an error and exited 1 — no artifact, no
    traceback, no record of why the model stopped.
    """

    def test_slice_review_writes_a_failure_artifact(
        self, cli_runner: CliRunner, tmp_path: Path
    ) -> None:
        from squadron.providers.errors import ProviderError

        reviews = tmp_path / "project-documents/user/reviews"
        reviews.mkdir(parents=True)
        prior = reviews / "917-review.slice.review-artifact-integrity.md"
        prior.write_text("---\nverdict: PASS\n---\n\nA previous, passing run.\n")

        with (
            patch(
                "squadron.cli.commands.review._resolve_slice_number",
                return_value=_slice_info_for(tmp_path),
            ),
            patch(
                "squadron.cli.commands.review._execute_review",
                new=AsyncMock(side_effect=ProviderError(_PROVIDER_FAILURE, tool_calls_made=0)),
            ),
        ):
            result = cli_runner.invoke(app, ["review", "slice", "917", "--cwd", str(tmp_path)])

        assert result.exit_code == 1
        written = prior.read_text()
        assert "## Provider Failure" in written
        assert f"verdict: {Verdict.UNKNOWN.value}" in written
        assert "finish_reason='length'" in written
        # The prior verdict is preserved, not overwritten in place.
        archived = list((reviews / "archive").glob("*.md"))
        assert len(archived) == 1
        assert "A previous, passing run." in archived[0].read_text()

    def test_no_save_writes_nothing(self, cli_runner: CliRunner, tmp_path: Path) -> None:
        from squadron.providers.errors import ProviderError

        reviews = tmp_path / "project-documents/user/reviews"
        reviews.mkdir(parents=True)

        with (
            patch(
                "squadron.cli.commands.review._resolve_slice_number",
                return_value=_slice_info_for(tmp_path),
            ),
            patch(
                "squadron.cli.commands.review._execute_review",
                new=AsyncMock(side_effect=ProviderError(_PROVIDER_FAILURE)),
            ),
        ):
            result = cli_runner.invoke(
                app, ["review", "slice", "917", "--cwd", str(tmp_path), "--no-save"]
            )

        assert result.exit_code == 1
        assert list(reviews.glob("*.md")) == []

    def test_arch_review_writes_a_failure_artifact(self, cli_runner: CliRunner, tmp_path: Path) -> None:
        """review arch builds its target before the run, so it has one here."""
        from squadron.providers.errors import ProviderError

        reviews = tmp_path / "project-documents/user/reviews"
        reviews.mkdir(parents=True)
        arch_doc = tmp_path / "900-arch.maintenance.md"
        arch_doc.write_text("# Architecture\n")

        with (
            patch(
                "squadron.cli.commands.review._resolve_arch_file",
                return_value=str(arch_doc),
            ),
            patch(
                "squadron.cli.commands.review.ContextForgeClient",
                side_effect=ContextForgeNotAvailable("no cf in tests"),
            ),
            patch(
                "squadron.cli.commands.review._execute_review",
                new=AsyncMock(side_effect=ProviderError(_PROVIDER_FAILURE)),
            ),
        ):
            result = cli_runner.invoke(app, ["review", "arch", "900", "--cwd", str(tmp_path)])

        assert result.exit_code == 1
        written = list(reviews.glob("900-review.arch.*.md"))
        assert len(written) == 1
        assert "## Provider Failure" in written[0].read_text()

    def test_failure_without_a_target_still_exits_one(
        self, cli_runner: CliRunner, tmp_path: Path, doc_files: tuple[str, str]
    ) -> None:
        """A path-based review has no slice to name an artifact after."""
        from squadron.providers.errors import ProviderError

        input_doc, against_doc = doc_files
        reviews = tmp_path / "project-documents/user/reviews"
        reviews.mkdir(parents=True)

        with patch(
            "squadron.cli.commands.review._execute_review",
            new=AsyncMock(side_effect=ProviderError(_PROVIDER_FAILURE)),
        ):
            result = cli_runner.invoke(
                app,
                ["review", "slice", input_doc, "--against", against_doc, "--cwd", str(tmp_path)],
            )

        assert result.exit_code == 1
        assert list(reviews.glob("*.md")) == []


class TestOutputBudgetThreading:
    """Slice 924 B.11: the alias's budget is read while its name is known."""

    def test_alias_budget_reaches_run_review_with_profile(
        self,
        cli_runner: CliRunner,
        patch_run_review: AsyncMock,
        doc_files: tuple[str, str],
        tmp_path: Path,
    ) -> None:
        toml_file = tmp_path / "models.toml"
        toml_file.write_text(
            '[aliases.budgeted]\nprofile = "openrouter"\nmodel = "x/y"\nmax_output_tokens = 4096\n'
        )
        input_doc, against_doc = doc_files
        with patch("squadron.models.aliases.models_toml_path", return_value=toml_file):
            result = cli_runner.invoke(
                app,
                ["review", "slice", input_doc, "--against", against_doc, "--model", "budgeted"],
            )

        assert result.exit_code == 0, result.output
        assert patch_run_review.call_args.kwargs["max_output_tokens"] == 4096
