"""Save-outcome tests for every review subcommand (slice 916, issue #70).

The prior model was a bare ``saved`` boolean initialized to ``True``, so a
review that was never persistable reported success for a write that was never
attempted. These tests pin all four outcomes across all four subcommands.

Assertions are on exit codes, the ``SaveOutcome`` enum, and whether an artifact
appeared — never on warning text, which is not logical structure.
"""

from __future__ import annotations

from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest
from typer.testing import CliRunner

from squadron.cli.app import app
from squadron.cli.commands.review import SaveOutcome, _resolve_save_outcome, _worst_outcome
from squadron.review.models import ReviewResult, Verdict


@pytest.fixture
def cli_runner() -> CliRunner:
    return CliRunner()


def _result(verdict: Verdict = Verdict.PASS) -> ReviewResult:
    return ReviewResult(
        verdict=verdict,
        findings=[],
        raw_output="## Summary\nPASS\n",
        template_name="code",
        input_files={"cwd": "."},
    )


@pytest.fixture
def mock_run_review():
    with patch(
        "squadron.cli.commands.review.run_review_with_profile",
        new_callable=AsyncMock,
        return_value=_result(),
    ) as mock:
        yield mock


@pytest.fixture
def docs(tmp_path: Path) -> tuple[str, str]:
    input_doc = tmp_path / "input.md"
    against_doc = tmp_path / "against.md"
    input_doc.write_text("# input\n")
    against_doc.write_text("# against\n")
    return str(input_doc), str(against_doc)


def _argv(subcommand: str, docs: tuple[str, str]) -> list[str]:
    """Minimal invocation of each subcommand with no slice identifier."""
    input_doc, against_doc = docs
    if subcommand == "code":
        return ["review", "code", "--files", "**/*"]
    argv = ["review", subcommand, input_doc]
    if subcommand in ("slice", "tasks"):
        argv += ["--against", against_doc]
    return argv


SUBCOMMANDS = ["slice", "arch", "tasks", "code"]


class TestSaveOutcomeResolution:
    """The outcome helper itself — the unit every subcommand shares."""

    def test_no_save_is_suppressed_without_attempting(self) -> None:
        calls: list[int] = []
        outcome = _resolve_save_outcome(
            no_save=True,
            target="slice",
            save=lambda _info: calls.append(1) or True,
            review_type="code",
        )
        assert outcome == SaveOutcome.SUPPRESSED
        assert calls == []

    def test_not_persistable_does_not_attempt(self) -> None:
        calls: list[int] = []
        outcome = _resolve_save_outcome(
            no_save=False,
            target=None,
            save=lambda _info: calls.append(1) or True,
            review_type="code",
        )
        assert outcome == SaveOutcome.NOT_PERSISTABLE
        assert calls == []

    def test_not_persistable_reason_defaults_to_existing_wording(
        self, caplog: pytest.LogCaptureFixture
    ) -> None:
        """slice 382, Task F.1/F.2: omitting the new parameter keeps today's wording."""
        with caplog.at_level("WARNING", logger="squadron.cli.commands.review"):
            _resolve_save_outcome(
                no_save=False,
                target=None,
                save=lambda _info: True,
                review_type="code",
            )
        warnings = [r.getMessage() for r in caplog.records if r.levelname == "WARNING"]
        assert any("no slice identifier" in message for message in warnings)

    def test_not_persistable_reason_is_overridable(self, caplog: pytest.LogCaptureFixture) -> None:
        """A caller whose "no target" case is not the slice-less one can say so.

        The sample reason used to be 382's "PR review persistence is not yet
        available (383)". 383 landed that persistence, so the string would now
        assert something false about this repository; the override mechanism it
        exercises is unchanged, so only the sample moved.
        """
        with caplog.at_level("WARNING", logger="squadron.cli.commands.review"):
            outcome = _resolve_save_outcome(
                no_save=False,
                target=None,
                save=lambda _info: True,
                review_type="code",
                not_persistable_reason="no reviewable target for this run",
            )
        assert outcome == SaveOutcome.NOT_PERSISTABLE
        warnings = [r.getMessage() for r in caplog.records if r.levelname == "WARNING"]
        assert any("no reviewable target for this run" in message for message in warnings)
        assert not any("no slice identifier" in message for message in warnings)

    def test_successful_write_is_saved(self) -> None:
        outcome = _resolve_save_outcome(
            no_save=False, target="slice", save=lambda _info: True, review_type="code"
        )
        assert outcome == SaveOutcome.SAVED

    def test_failed_write_is_unsaved(self) -> None:
        outcome = _resolve_save_outcome(
            no_save=False, target="slice", save=lambda _info: False, review_type="code"
        )
        assert outcome == SaveOutcome.UNSAVED

    @pytest.mark.parametrize(
        ("left", "right", "expected"),
        [
            (SaveOutcome.SAVED, SaveOutcome.UNSAVED, SaveOutcome.UNSAVED),
            (SaveOutcome.UNSAVED, SaveOutcome.SAVED, SaveOutcome.UNSAVED),
            (SaveOutcome.SAVED, SaveOutcome.SUPPRESSED, SaveOutcome.SAVED),
            (SaveOutcome.NOT_PERSISTABLE, SaveOutcome.SAVED, SaveOutcome.NOT_PERSISTABLE),
        ],
    )
    def test_worst_outcome_keeps_the_more_serious(
        self, left: SaveOutcome, right: SaveOutcome, expected: SaveOutcome
    ) -> None:
        """A multi-part tasks review reports the worst thing that happened."""
        assert _worst_outcome(left, right) == expected


class TestNotPersistableAcrossSubcommands:
    """No slice identifier: exit on verdict, but warn — both halves matter.

    Exit 0 alone was the bug's symptom; a silent exit 0 is what let an
    unwritten review look like a successful one.
    """

    @pytest.mark.parametrize("subcommand", SUBCOMMANDS)
    def test_exits_on_verdict_and_warns(
        self,
        subcommand: str,
        cli_runner: CliRunner,
        mock_run_review: AsyncMock,
        docs: tuple[str, str],
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        with caplog.at_level("WARNING", logger="squadron.cli.commands.review"):
            result = cli_runner.invoke(app, _argv(subcommand, docs))

        assert result.exit_code == 0, result.output
        warnings = [
            r for r in caplog.records if r.levelname == "WARNING" and "not saved" in r.getMessage()
        ]
        assert warnings, "a not-persistable review must be reported, not silently dropped"

    @pytest.mark.parametrize("subcommand", SUBCOMMANDS)
    def test_no_save_is_quiet(
        self,
        subcommand: str,
        cli_runner: CliRunner,
        mock_run_review: AsyncMock,
        docs: tuple[str, str],
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        """--no-save is a deliberate choice, so it earns no warning."""
        with caplog.at_level("WARNING", logger="squadron.cli.commands.review"):
            result = cli_runner.invoke(app, [*_argv(subcommand, docs), "--no-save"])

        assert result.exit_code == 0, result.output
        warnings = [
            r for r in caplog.records if r.levelname == "WARNING" and "not saved" in r.getMessage()
        ]
        assert warnings == []


class TestFailedSaveExitsOne:
    """An attempted write that failed exits 1 regardless of a PASS verdict."""

    @pytest.mark.parametrize("subcommand", SUBCOMMANDS)
    def test_oserror_on_save_exits_one(
        self,
        subcommand: str,
        cli_runner: CliRunner,
        mock_run_review: AsyncMock,
        docs: tuple[str, str],
        tmp_path: Path,
    ) -> None:
        # A real design_file and arch_file: review_slice and review_tasks both
        # exit 1 at their own "no design file" guard, so a None here would make
        # this test pass without the save ever being attempted.
        design = tmp_path / "916-slice.probe.md"
        design.write_text("# design\n")
        arch = tmp_path / "100-arch.probe.md"
        arch.write_text("# arch\n")
        tasks = tmp_path / "916-tasks.probe.md"
        tasks.write_text("# tasks\n")
        slice_info = {
            "index": 916,
            "name": "Probe",
            "slice_name": "probe",
            "design_file": str(design),
            "task_files": [tasks.name],
            "arch_file": str(arch),
            "project": "squadron",
        }

        if subcommand == "arch":
            argv = ["review", "arch", "916"]
        elif subcommand == "code":
            # A named single reviewer: a slice's diff would otherwise get the recipe.
            argv = ["review", "code", "916", "--files", "**/*", "--model", "haiku-xhigh"]
        else:
            argv = ["review", subcommand, "916", "--against", docs[1]]

        with (
            patch(
                "squadron.cli.commands.review._resolve_slice_number",
                return_value=slice_info,
            ),
            patch(
                "squadron.cli.commands.review.resolve_slice_info",
                return_value=slice_info,
            ),
            patch(
                "squadron.cli.commands.review.save_review_result",
                side_effect=OSError("read-only filesystem"),
            ),
            patch(
                "squadron.cli.commands.review.resolve_slice_diff_range",
                return_value="HEAD~1...HEAD",
            ),
            patch(
                "squadron.cli.commands.review.extract_diff_paths",
                return_value=["app.py"],
            ),
            patch(
                "squadron.cli.commands.review._resolve_arch_file",
                return_value=docs[0],
            ),
            # The code path would otherwise run a real git diff against the host
            # repo, so its exit 1 could come from the scope guard rather than
            # from the failed save.
            patch("squadron.cli.commands.review.assert_reviewable_scope"),
            patch(
                "squadron.cli.commands.review.TASKS_DIR",
                tmp_path,
            ),
        ):
            result = cli_runner.invoke(app, argv)

        assert result.exit_code == 1, result.output
        # The exit must come from the failed write, not from an earlier guard:
        # without this the test passes for the wrong reason on every subcommand
        # whose preconditions happen to fail first.
        assert mock_run_review.called, (
            f"{subcommand}: review never ran, so exit 1 did not come from the save"
        )


class TestImposedConcernsExitCode:
    """Slice 927 D4: an imposed CONCERNS exits the same as any other CONCERNS.

    _exit_on only escalates on FAIL or a failed save; CONCERNS is not special-
    cased, imposed or not. Read from _exit_on rather than hardcoding a guess
    (design SC4).
    """

    def test_imposed_concerns_exits_the_code_exit_on_assigns_to_concerns(
        self,
        cli_runner: CliRunner,
        docs: tuple[str, str],
    ) -> None:
        import click

        from squadron.cli.commands.review import SaveOutcome, _exit_on
        from squadron.review.coverage import COVERAGE_CATEGORY, COVERAGE_TITLE
        from squadron.review.models import ReviewFinding, Severity, VerdictSource

        imposed_result = ReviewResult(
            verdict=Verdict.CONCERNS,
            verdict_source=VerdictSource.IMPOSED,
            findings=[
                ReviewFinding(
                    severity=Severity.CONCERN,
                    title=COVERAGE_TITLE,
                    description="The diff was truncated and unread; verdict was PASS.",
                    category=COVERAGE_CATEGORY,
                )
            ],
            raw_output="## Summary\nPASS\n",
            template_name="code",
            input_files={"cwd": "."},
        )

        try:
            _exit_on(Verdict.CONCERNS, SaveOutcome.SAVED)
            expected_exit_code = 0
        except click.exceptions.Exit as exc:
            expected_exit_code = exc.exit_code

        with patch(
            "squadron.cli.commands.review.run_review_with_profile",
            new_callable=AsyncMock,
            return_value=imposed_result,
        ):
            result = cli_runner.invoke(app, ["review", "code", "--files", "**/*", "--no-save"])

        assert result.exit_code == expected_exit_code, result.output


class TestArchReviewsPersistAsArchReviews:
    """383 review, F001 — the only CLI-level assertion on a saved targetKind.

    ``sq review arch <index>`` wrote ``targetKind: slice`` into every artifact:
    the save closure reused the ``SliceInfo`` the *failure* path had built, and
    the ``ArchTarget`` branch guarding against that was unreachable, because
    the closure runs exactly when that ``SliceInfo`` is non-None. The migration
    test constructed ``ArchTarget`` directly and so never saw it.

    Asserted on the frontmatter the command actually wrote, not on the target
    type: the artifact is what downstream consumers (384/385) classify by, and
    a test on the type would pass again the moment the wiring regressed.
    """

    def test_a_saved_arch_review_is_keyed_arch_not_slice(
        self,
        cli_runner: CliRunner,
        mock_run_review: AsyncMock,
        tmp_path: Path,
    ) -> None:
        arch = tmp_path / "380-arch.pull-request-workflow.md"
        arch.write_text("# arch\n")
        reviews = tmp_path / "reviews"
        reviews.mkdir()

        with (
            patch(
                "squadron.cli.commands.review._resolve_arch_file",
                return_value=str(arch),
            ),
            # persistence's own default, not review.py's — that module never
            # imports REVIEWS_DIR, and _save_and_report passes no reviews_dir,
            # so this is the directory the arch save actually resolves.
            patch("squadron.review.persistence.REVIEWS_DIR", reviews),
            patch(
                "squadron.cli.commands.review.cf_project_name",
                return_value="squadron",
            ),
        ):
            result = cli_runner.invoke(app, ["review", "arch", "380"])

        assert result.exit_code == 0, result.output
        written = list(reviews.glob("*.md"))
        assert written, f"no artifact was saved: {result.output}"
        frontmatter = written[0].read_text(encoding="utf-8")
        assert "targetKind: arch" in frontmatter
        assert "targetKind: slice" not in frontmatter


class TestUnknownVerdictExitCode:
    """Issue #360: a review nobody could read is not a pass, on any subcommand."""

    @pytest.mark.parametrize("outcome_name", ["SAVED", "UNSAVED", "NOT_PERSISTABLE"])
    def test_unknown_verdict_exits_1(self, outcome_name: str) -> None:
        import click

        from squadron.cli.commands.review import SaveOutcome, _exit_on

        with pytest.raises(click.exceptions.Exit) as exc_info:
            _exit_on(Verdict.UNKNOWN, SaveOutcome[outcome_name])

        assert exc_info.value.exit_code == 1

    @pytest.mark.parametrize("verdict", [Verdict.PASS, Verdict.CONCERNS])
    def test_a_readable_saved_review_still_exits_0(self, verdict: Verdict) -> None:
        from squadron.cli.commands.review import SaveOutcome, _exit_on

        _exit_on(verdict, SaveOutcome.SAVED)
