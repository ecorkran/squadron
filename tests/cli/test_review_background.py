"""``sq review ... --background`` (slice 484)."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Annotated

import pytest
import typer
from click.testing import Result
from typer.testing import CliRunner

from squadron.cli.commands import review_background
from squadron.cli.commands.review_background import REFUSED_OPTIONS
from squadron.cli.commands.review_output import OutputMode
from squadron.pipeline.background_review import BackgroundReviewStore, ReviewType
from squadron.pipeline.run_lock import project_run_lock
from squadron.review.persistence import REVIEWS_DIR
from tests.cli.background.review_project import (
    ARCH_FILE,
    SLICE,
    design_file,
    failure_of,
    refused_review,
    saved_reviews,
    start_review,
)
from tests.cli.background.support import ALIAS, CfMode, Scratch, finish

KEYS = [
    "kind",
    "started",
    "run_id",
    "pipeline",
    "resumed",
    "review",
    "working_directory",
    "log_path",
    "pid",
    "failure",
]

# --- what is refused before there is a worker --------------------------------


def _app(review_type: ReviewType) -> typer.Typer:
    """A command with every option that the launcher looks at."""
    small = typer.Typer()

    @small.command()
    def review(
        ctx: typer.Context,
        target: str | None = typer.Argument(None),
        max_rounds: int | None = typer.Option(None, "--max"),
        revise_model: str | None = typer.Option(None, "--revise-model"),
        no_save: bool = typer.Option(False, "--no-save"),
        from_file: Annotated[Path | None, typer.Option("--from")] = None,
        drop: Annotated[list[str] | None, typer.Option("--drop")] = None,
        dry_run: bool = typer.Option(False, "--dry-run"),
        output: str = typer.Option(OutputMode.TERMINAL.value, "--output"),
        output_path: str | None = typer.Option(None, "--output-path"),
    ) -> None:
        review_background.start_review(review_type, ctx)

    return small


def _start(*arguments: str, review_type: ReviewType = ReviewType.SLICE) -> Result:
    result = CliRunner().invoke(_app(review_type), list(arguments))
    if result.exception is not None and not isinstance(result.exception, SystemExit):
        raise result.exception
    return result


def _refusal(*arguments: str, review_type: ReviewType = ReviewType.SLICE) -> tuple[str, str]:
    """The kind and the message of a start that must fail; checks the rest of the document."""
    result = _start(*arguments, review_type=review_type)
    assert (result.exit_code, result.stderr) == (1, "")
    document = json.loads(result.stdout)
    failure = document.pop("failure")
    assert document == {
        "kind": "review",
        "started": False,
        "run_id": None,
        "pipeline": None,
        "resumed": False,
        "review": {"type": review_type.value, "target": None},
        "working_directory": None,
        "log_path": None,
        "pid": None,
    }
    assert (failure["holder"], failure["paused_run"]) == (None, None)
    return failure["kind"], failure["message"]


#: The refused options that take a value.
VALUES = {"--max": "1", "--revise-model": "opus", "--from": "saved.json", "--drop": "F001"}


@pytest.mark.usefixtures("no_worker")
@pytest.mark.parametrize("flag", REFUSED_OPTIONS.values())
def test_a_refused_option_is_named(flag: str) -> None:
    value = [VALUES[flag]] if flag in VALUES else []
    assert _refusal("484", flag, *value) == (
        "invalid_parameter",
        f"{flag} cannot be combined with --background.",
    )
    assert not BackgroundReviewStore().records_dir.exists()


@pytest.mark.usefixtures("no_worker")
@pytest.mark.parametrize(
    ("arguments", "message"),
    [
        (["--output", "xml"], "--output is one of terminal, json, file, not 'xml'."),
        (["--output", "file"], "--output file needs --output-path."),
    ],
)
def test_an_output_that_cannot_work(arguments: list[str], message: str) -> None:
    assert _refusal("484", *arguments) == ("invalid_parameter", message)
    assert not BackgroundReviewStore().records_dir.exists()


@pytest.mark.usefixtures("no_worker")
@pytest.mark.parametrize("arguments", [[], ["  "]])
def test_a_pull_request_review_needs_its_target(arguments: list[str]) -> None:
    kind, message = _refusal(*arguments, review_type=ReviewType.PR)
    assert (kind, message) == (
        "missing_parameter",
        "--background needs the pull request to review.",
    )


@pytest.mark.usefixtures("no_worker")
def test_another_platform_is_refused_first(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("squadron.cli.background.start.SUPPORTED_PLATFORMS", {})
    assert _refusal("484", "--no-save")[0] == "unsupported_platform"


@pytest.mark.usefixtures("no_worker")
def test_a_directory_that_cannot_be_made() -> None:
    records_dir = BackgroundReviewStore().records_dir
    records_dir.parent.mkdir(parents=True, exist_ok=True)
    records_dir.write_text("in the way")
    kind, message = _refusal("484")
    assert kind == "log_failed"
    assert message.startswith("cannot write the review's log: ")


@pytest.mark.usefixtures("no_worker")
def test_a_directory_that_is_not_writable() -> None:
    records_dir = BackgroundReviewStore().records_dir
    records_dir.mkdir(parents=True)
    records_dir.chmod(0o500)
    try:
        assert _refusal("484")[0] == "log_failed"
        assert list(records_dir.iterdir()) == []
    finally:
        records_dir.chmod(0o700)


# --- a slice design ----------------------------------------------------------

DESIGN = design_file(SLICE)
SLICE_REVIEW = f"{SLICE}-review.slice.example.md"
#: What two reviews of one thing differ in: dates and durations.
_TIMES = re.compile(r"(dateCreated|dateUpdated|[Dd]uration\w*): .*")


def _without_times(path: Path) -> str:
    return _TIMES.sub("*", path.read_text())


@pytest.mark.parametrize("arguments", [["--max", "2"], ["--revise-model", ALIAS], ["--no-save"]])
def test_options_that_a_slice_review_refuses(review_scratch: Scratch, arguments: list[str]) -> None:
    failure = failure_of(refused_review(review_scratch, "slice", str(SLICE), *arguments))
    assert failure["kind"] == "invalid_parameter"
    assert str(failure["message"]).startswith(arguments[0])


def test_a_slice_by_number(review_scratch: Scratch) -> None:
    file = review_scratch.project / REVIEWS_DIR / SLICE_REVIEW
    assert review_scratch.run_sq("review", "slice", str(SLICE), "--model", ALIAS).code == 0
    in_the_foreground = _without_times(file)
    file.unlink()
    review_scratch.model.hold()

    receipt = start_review(review_scratch, "slice", str(SLICE))
    review_id, pid = str(receipt["run_id"]), receipt["pid"]
    log = review_scratch.reviews.records_dir / f"{review_id}.log"
    assert list(receipt) == KEYS
    assert receipt == {
        "kind": "review",
        "started": True,
        "run_id": review_id,
        "pipeline": None,
        "resumed": False,
        "review": {"type": "slice", "target": str(SLICE)},
        "working_directory": str(review_scratch.project),
        "log_path": str(log),
        "pid": pid,
        "failure": None,
    }
    record = review_scratch.reviews.load(review_id)
    assert record.owner is not None and record.owner.pid == pid
    assert (record.status, record.log_path) == ("running", str(log))
    assert (record.target, record.named, record.model) == (str(SLICE), True, ALIAS)
    assert record.project_root == str(review_scratch.project)

    review_scratch.model.release()
    record = review_scratch.wait_for_review(receipt)
    assert (record.status, record.failure, record.post) == ("completed", None, None)
    # The stub's answer has no Coverage section, which makes its PASS a CONCERNS.
    assert [(saved.path, saved.verdict) for saved in record.reviews] == [(str(file), "CONCERNS")]
    assert _without_times(file) == in_the_foreground
    assert "Saved review to " in log.read_text()


def test_a_review_outlives_its_caller_and_the_terminal(review_scratch: Scratch) -> None:
    review_scratch.model.hold()
    receipt = review_scratch.run_sq_from_a_lost_terminal(
        "review", "slice", str(SLICE), "--background", "--model", ALIAS
    )
    review_scratch.model.wait_for_request()
    assert review_scratch.workers() == [receipt["pid"]]
    review_scratch.model.release()
    assert review_scratch.wait_for_review(receipt).status == "completed"
    assert saved_reviews(review_scratch.project) == [SLICE_REVIEW]


def test_a_design_by_its_path_without_context_forge(review_scratch: Scratch) -> None:
    review_scratch.cf.set(CfMode.FAIL)
    receipt = start_review(review_scratch, "slice", DESIGN, "--against", ARCH_FILE)
    assert receipt["review"] == {"type": "slice", "target": DESIGN}
    record = review_scratch.wait_for_review(receipt)
    assert (record.status, record.named) == ("completed", False)
    file = Path.home() / ".config" / "squadron" / "reviews" / "unnamed" / f"{receipt['run_id']}.md"
    assert [saved.path for saved in record.reviews] == [str(file)]
    assert "targetKind: unnamed" in file.read_text()
    assert saved_reviews(review_scratch.project) == []
    assert "is saved without a name" in Path(record.log_path).read_text()


def test_one_review_of_a_slice_at_a_time(review_scratch: Scratch) -> None:
    review_scratch.model.hold()
    receipt = start_review(review_scratch, "slice", str(SLICE))
    refused = refused_review(review_scratch, "slice", DESIGN, "--against", ARCH_FILE)
    assert refused["review"] == {"type": "slice", "target": str(SLICE)}
    assert refused["working_directory"] == str(review_scratch.project)
    failure = failure_of(refused)
    assert failure["kind"] == "review_running"
    assert failure["holder"] == {"pid": receipt["pid"], "run_id": receipt["run_id"]}


def test_a_slice_review_by_path_needs_its_architecture(review_scratch: Scratch) -> None:
    refused = refused_review(review_scratch, "slice", DESIGN)
    assert failure_of(refused)["kind"] == "missing_parameter"
    assert refused["review"] == {"type": "slice", "target": str(SLICE)}


def test_a_foreground_review_beside_a_background_one(review_scratch: Scratch) -> None:
    foreground = ("review", "slice", str(SLICE), "--model", ALIAS)
    assert review_scratch.run_sq(*foreground).code == 0
    assert not review_scratch.reviews.records_dir.exists()
    review_scratch.model.hold()
    receipt = start_review(review_scratch, "slice", str(SLICE))
    second = review_scratch.start_sq(*foreground)
    review_scratch.model.wait_for_request(3)
    review_scratch.model.release()
    assert finish(second).code == 0
    assert review_scratch.wait_for_review(receipt).status == "completed"
    assert [review.run_id for review in review_scratch.reviews.scan().reviews] == [receipt["run_id"]]


def test_a_review_needs_no_run_lock(review_scratch: Scratch) -> None:
    with project_run_lock(str(review_scratch.project)):
        receipt = start_review(review_scratch, "slice", str(SLICE))
        assert review_scratch.wait_for_review(receipt).status == "completed"
