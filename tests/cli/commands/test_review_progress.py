"""What a review command tells the job of its background process (slice 484 D6).

A fake job is put into the context that the command's own context is made from, as the
background start does. The other tests of the review commands run without one.
"""

from __future__ import annotations

from pathlib import Path
from unittest.mock import AsyncMock, patch

import httpx
import pytest
import typer
from openai import RateLimitError
from typer.core import TyperCommand
from typer.testing import CliRunner, Result

from squadron.cli.app import app
from squadron.cli.commands import review_recipe as cli_review_recipe
from squadron.cli.commands.review_progress import (
    REVIEW_JOB_META,
    current_review_job,
    failing_as,
    note_end,
    note_failed,
    note_posted,
    note_saved,
)
from squadron.cli.current_context import running
from squadron.codehost.errors import CodeHostError
from squadron.models import aliases
from squadron.pipeline.review_job import ReviewFailureKind as Failed
from squadron.providers.errors import ProviderError
from squadron.recipes import recipe_review
from squadron.recipes.recipe_search import PROJECT_RECIPES_DIR
from squadron.review.models import ReviewFinding, ReviewResult, Severity, Verdict
from tests.cli.pr_inline_support import finding, read_script, summary_write
from tests.cli.pr_judge_support import JUDGE_OPTIONS, JudgeHarness, judged_diff
from tests.cli.pr_post_support import arm, fail, stub_review_result
from tests.recipes.conftest import RECIPE_ALIASES
from tests.recipes.support import (
    RECIPE_NAME,
    RECIPE_TEXT,
    FakeRecipeSink,
    ScriptedReviewCall,
    review_finding,
    review_result,
)
from tests.review.task_gate_support import (
    CLEAN_BODY,
    OFFENDING_BODY,
    SINGLE,
    SPLIT,
    cf_client,
    write_project,
)

REVIEW = "squadron.cli.commands.review"
ARCH = "project-documents/user/architecture/100-arch.demo.md"

type Note = tuple[object, ...]


class FakeJob:
    """Keeps what it was told, in order."""

    def __init__(self) -> None:
        self.notes: list[Note] = []

    def saved(self, path: Path, verdict: Verdict, counts: dict[str, int]) -> None:
        assert path.is_absolute() and path.is_file()
        self.notes.append(("saved", path.name, verdict.value, counts))

    def not_saved(self, message: str) -> None:
        self.notes.append(("not_saved", message))

    def posted(self) -> None:
        self.notes.append(("posted",))

    def failed(self, kind: str | None, message: str | None) -> None:
        self.notes.append(("failed", kind, message))

    def reached_end(self) -> None:
        self.notes.append(("end",))

    @property
    def steps(self) -> list[object]:
        """The notes without their details."""
        return [note[0] for note in self.notes]


def _context(job: FakeJob) -> typer.Context:
    context = typer.Context(TyperCommand("sq"))
    context.meta[REVIEW_JOB_META] = job
    return context


def _run(*arguments: str) -> tuple[Result, FakeJob]:
    job = FakeJob()
    return CliRunner().invoke(app, ["review", *arguments], parent=_context(job)), job


def _counts(**counts: int) -> dict[str, int]:
    return {"fail": 0, "concern": 0, "note": 0, "pass": 0} | counts


def _rate_limited() -> RateLimitError:
    response = httpx.Response(429, request=httpx.Request("POST", "http://models.example"))
    return RateLimitError("slow down", response=response, body=None)


class TestNotes:
    def test_without_a_context_nothing_happens(self) -> None:
        assert current_review_job() is None
        note_saved(review_result([]), [])
        note_failed(None, "why")
        note_posted()
        note_end()

    def test_without_a_job_an_exception_passes_through(self) -> None:
        with (
            running(typer.Context(TyperCommand("sq"))),
            pytest.raises(ValueError),
            failing_as(Failed.POST_FAILED),
        ):
            raise ValueError("why")

    def test_an_empty_text_counts_as_none(self) -> None:
        job = FakeJob()
        with running(_context(job)):
            note_failed(None, "")
        assert job.notes == [("failed", None, None)]

    @pytest.mark.parametrize(
        ("raised", "cause", "message"),
        [
            (ValueError("why"), None, "why"),
            (ValueError(), None, "ValueError"),
            (typer.Exit(1), ValueError("why"), "why"),
            (typer.Exit(1), None, None),
            (typer.Exit(1), CodeHostError("no access", fix_hint="Sign in."), "no access\nSign in."),
        ],
    )
    def test_the_message_of_what_leaves_a_block(
        self, raised: Exception, cause: Exception | None, message: str | None
    ) -> None:
        job = FakeJob()
        with running(_context(job)), pytest.raises(type(raised)), failing_as(Failed.POST_FAILED):
            raise raised from cause
        assert job.notes == [("failed", Failed.POST_FAILED, message)]

    def test_a_block_that_ends_well_is_not_noted(self) -> None:
        job = FakeJob()
        with running(_context(job)), failing_as(Failed.POST_FAILED):
            pass
        assert job.notes == []


@pytest.fixture
def project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    document = tmp_path / ARCH
    document.parent.mkdir(parents=True)
    document.write_text("# Architecture: Demo\n")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(f"{REVIEW}.cf_project_name", lambda: "demo")
    return tmp_path


def _single(answer: ReviewResult | Exception, *arguments: str) -> tuple[Result, FakeJob]:
    mock = AsyncMock(side_effect=[answer])
    with patch(f"{REVIEW}.run_review_with_profile", mock):
        return _run(*(arguments or ("arch", "100")), "--model", "haiku")


class TestSingleModel:
    @pytest.mark.parametrize(
        ("verdict", "code"), [(Verdict.PASS, 0), (Verdict.FAIL, 2), (Verdict.UNKNOWN, 1)]
    )
    def test_a_saved_review(self, project: Path, verdict: Verdict, code: int) -> None:
        findings = [review_finding("a", Severity.FAIL), review_finding("b"), review_finding("c")]
        result, job = _single(review_result(findings, verdict))
        assert result.exit_code == code, result.output
        counts = _counts(fail=1, concern=2)
        assert job.notes == [
            ("saved", "100-review.arch.demo.md", verdict.value, counts),
            ("end",),
        ]

    def test_a_file_that_cannot_be_written(self, project: Path) -> None:
        with patch(f"{REVIEW}.save_review_result", side_effect=OSError("disk full")):
            result, job = _single(review_result([], Verdict.FAIL))
        assert result.exit_code == 2
        # The reason comes first, and only the first one counts.
        assert job.notes[0] == ("not_saved", "disk full")
        assert job.steps == ["not_saved", "not_saved", "end"]

    def test_a_provider_that_fails_names_the_failure_file(self, project: Path) -> None:
        result, job = _single(ProviderError("quota exceeded"))
        assert result.exit_code == 1
        ((_, kind, message),) = job.notes
        assert kind is Failed.PROVIDER_ERROR
        text, _, recorded = str(message).partition("\nProvider failure recorded: ")
        assert text == "quota exceeded"
        assert Path(recorded).is_absolute() and Path(recorded).is_file()

    def test_a_provider_that_fails_without_a_failure_file(self, project: Path) -> None:
        _, job = _single(ProviderError("quota exceeded"), "arch", ARCH)
        assert job.notes == [("failed", Failed.PROVIDER_ERROR, "quota exceeded")]

    def test_a_rate_limit(self, project: Path) -> None:
        _, job = _single(_rate_limited())
        assert job.notes == [("failed", Failed.PROVIDER_ERROR, "slow down")]

    def test_any_other_error_has_no_kind(self, project: Path) -> None:
        _, job = _single(RuntimeError("a bug"))
        assert job.notes == [("failed", None, "a bug")]

    @pytest.mark.parametrize("background", [True, False])
    def test_only_the_log_of_a_background_review_gets_the_traceback(
        self, project: Path, caplog: pytest.LogCaptureFixture, background: bool
    ) -> None:
        mock = AsyncMock(side_effect=KeyError("choices"))
        parent = _context(FakeJob()) if background else None
        arguments = ["review", "arch", "100", "--model", "haiku"]
        with patch(f"{REVIEW}.run_review_with_profile", mock):
            result = CliRunner().invoke(app, arguments, parent=parent)
        assert result.exit_code == 1
        assert "Error: Review failed — 'choices'" in result.output
        logged = [record.exc_info for record in caplog.records if record.name == REVIEW]
        assert [info[0] for info in logged if info] == ([KeyError] if background else [])


class TestTasks:
    def _tasks(
        self, root: Path, bodies: dict[str, str], answers: list[ReviewResult | Exception]
    ) -> tuple[Result, FakeJob]:
        write_project(root, bodies)
        mock = AsyncMock(side_effect=answers)
        with (
            patch(f"{REVIEW}.ContextForgeClient", return_value=cf_client(list(bodies))),
            patch(f"{REVIEW}.run_review_with_profile", mock),
        ):
            result, job = _run("tasks", "194", "--model", "haiku", "--cwd", str(root))
        assert mock.await_count == len(answers)
        return result, job

    def test_the_provider_fails_on_the_second_part(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.chdir(tmp_path)
        answers = [review_result([], Verdict.PASS), ProviderError("quota exceeded")]
        result, job = self._tasks(tmp_path, dict.fromkeys(SPLIT, CLEAN_BODY), answers)
        assert result.exit_code == 1
        first, second = job.notes
        assert first == ("saved", "194-review.tasks.loop-step-type.part-1.md", "PASS", _counts())
        assert second[1] is Failed.PROVIDER_ERROR
        assert str(second[2]).startswith("quota exceeded")

    def test_the_gate_saves_its_result_too(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.chdir(tmp_path)
        result, job = self._tasks(tmp_path, {SINGLE[0]: OFFENDING_BODY}, [])
        assert result.exit_code == 2
        saved, end = job.notes
        assert saved[:3] == ("saved", "194-review.tasks.loop-step-type.md", "FAIL")
        assert end == ("end",)


class TestRecipe:
    @pytest.fixture(autouse=True)
    def recipe(self, project: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        recipes = project / PROJECT_RECIPES_DIR
        recipes.mkdir(parents=True)
        reviewers_only = "\n".join(RECIPE_TEXT.splitlines()[:2])
        (recipes / f"{RECIPE_NAME}.yaml").write_text(reviewers_only)
        monkeypatch.setattr(aliases, "load_user_aliases", lambda: dict(RECIPE_ALIASES))
        monkeypatch.setattr(cli_review_recipe, "metrology_recipe_sink", lambda cwd: FakeRecipeSink())

    def _recipe(self, monkeypatch: pytest.MonkeyPatch, **answers: object) -> tuple[Result, FakeJob]:
        script = ScriptedReviewCall({alias: [answer] for alias, answer in answers.items()})  # type: ignore[misc]
        monkeypatch.setattr(recipe_review, "run_review_with_profile", script)
        return _run("arch", "100", "--model", RECIPE_NAME)

    def test_a_saved_review(self, monkeypatch: pytest.MonkeyPatch) -> None:
        clean = review_result([], Verdict.PASS)
        answers = {"rev-a": clean, "rev-b": review_result([review_finding("a")])}
        result, job = self._recipe(monkeypatch, **answers)
        assert result.exit_code == 0, result.output
        assert job.notes == [
            ("saved", "100-review.arch.demo.md", "CONCERNS", _counts(concern=1)),
            ("end",),
        ]

    def test_no_usable_answer_names_each_failed_stage(self, monkeypatch: pytest.MonkeyPatch) -> None:
        answers = {"rev-a": ProviderError("quota exceeded"), "rev-b": ProviderError("no such model")}
        result, job = self._recipe(monkeypatch, **answers)
        assert result.exit_code == 1
        saved, (_, kind, message) = job.notes
        assert saved[2] == "UNKNOWN"
        assert kind is Failed.NO_VERDICT
        for alias, reason in (("rev-a", "quota exceeded"), ("rev-b", "no such model")):
            (line,) = [line for line in str(message).splitlines() if alias in line]
            assert reason in line and "failed stage" in line

    @pytest.mark.parametrize(
        ("error", "kind", "message"),
        [
            (ProviderError("quota exceeded"), Failed.PROVIDER_ERROR, "quota exceeded"),
            (_rate_limited(), Failed.PROVIDER_ERROR, "slow down"),
            (RuntimeError("a bug"), None, "a bug"),
        ],
    )
    def test_an_error_that_ends_the_recipe(
        self, error: Exception, kind: Failed | None, message: str
    ) -> None:
        with patch.object(cli_review_recipe, "run_recipe_review", AsyncMock(side_effect=error)):
            result, job = _run("arch", "100", "--model", RECIPE_NAME)
        assert result.exit_code == 1
        assert job.notes == [("failed", kind, message)]


FAIL_FINDING = finding("a false fail", "src/a.py:1", Severity.FAIL)


class TestPullRequest:
    ARGUMENTS = ("pr", "83", "--no-tools", "--post")
    SAVED = "pr-83-review.code.ecorkran-squadron.md"

    @pytest.fixture(autouse=True)
    def reviews(
        self, pr_review_repo: Path, judge_harness: JudgeHarness, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._review(monkeypatch, Verdict.FAIL, FAIL_FINDING)

    def _review(
        self, monkeypatch: pytest.MonkeyPatch, verdict: Verdict, *findings: ReviewFinding
    ) -> None:
        def fake(*_: object, **__: object) -> ReviewResult:
            return stub_review_result(verdict=verdict, findings=list(findings))

        monkeypatch.setattr("squadron.cli.commands.review_pr._run_review_command", fake)

    def _pr(self, out: Path, *extra: str) -> tuple[Result, FakeJob]:
        return _run(*self.ARGUMENTS, "--reviews-dir", str(out), *extra)

    def test_the_judge_drops_the_finding_behind_a_fail(
        self, tmp_path: Path, patched_host: dict[str, object], judge_harness: JudgeHarness
    ) -> None:
        judge_harness.answers("DROP")
        arm(patched_host, *judged_diff(), *read_script(), *summary_write())
        result, job = self._pr(tmp_path / "out", *JUDGE_OPTIONS)
        assert result.exit_code == 0, result.output
        # The verdict is that of the saved file, not of what was posted.
        assert job.notes == [("saved", self.SAVED, "FAIL", _counts(fail=1)), ("posted",), ("end",)]

    def test_the_judge_cannot_answer(
        self, tmp_path: Path, patched_host: dict[str, object], judge_harness: JudgeHarness
    ) -> None:
        judge_harness.returns(ProviderError("quota exceeded"))
        arm(patched_host, *judged_diff(), *read_script(), *summary_write())
        result, job = self._pr(tmp_path / "out", *JUDGE_OPTIONS)
        assert result.exit_code == 1
        saved, (_, kind, message) = job.notes
        assert saved[0] == "saved"
        assert kind is Failed.JUDGE_FAILED
        assert "quota exceeded" in str(message)

    def test_the_answer_of_the_judge_cannot_be_applied(
        self,
        tmp_path: Path,
        patched_host: dict[str, object],
        judge_harness: JudgeHarness,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        judge_harness.answers("DROP")
        monkeypatch.setattr(
            "squadron.cli.commands.review_pr_judge.archive_existing_review", lambda _: False
        )
        arm(patched_host, *judged_diff(), *read_script(), *summary_write())
        _, job = self._pr(tmp_path / "out", *JUDGE_OPTIONS)
        assert job.steps == ["saved", "failed"]
        assert job.notes[1][1] is Failed.JUDGE_FAILED
        assert "cannot write the judge record" in str(job.notes[1][2])

    def test_the_host_refuses_the_post(self, tmp_path: Path, patched_host: dict[str, object]) -> None:
        refused = fail(1, stdout='{"message": "Validation Failed", "status": "422"}')
        ((write, _), *_) = summary_write()
        arm(patched_host, *read_script(), (write, refused))
        result, job = self._pr(tmp_path / "out")
        assert result.exit_code == 1
        assert job.steps == ["saved", "failed"]
        assert job.notes[1][1] is Failed.POST_FAILED
        assert "Validation Failed" in str(job.notes[1][2])

    def test_the_review_cannot_be_saved(
        self, tmp_path: Path, patched_host: dict[str, object], monkeypatch: pytest.MonkeyPatch
    ) -> None:
        def full(*_: object, **__: object) -> Path:
            raise OSError("disk full")

        monkeypatch.setattr("squadron.cli.commands.review_pr.save_review_result", full)
        arm(patched_host, *read_script(), *summary_write())
        _, job = self._pr(tmp_path / "out")
        assert job.notes[0] == ("not_saved", "disk full")
        assert job.steps == ["not_saved", "not_saved", "posted", "end"]

    def test_without_a_post_nothing_is_noted_of_one(
        self, tmp_path: Path, patched_host: dict[str, object]
    ) -> None:
        arm(patched_host, *read_script())
        _, job = _run("pr", "83", "--no-tools", "--reviews-dir", str(tmp_path / "out"))
        assert job.steps == ["saved", "end"]
