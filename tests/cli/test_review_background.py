"""``sq review ... --background`` (slice 484)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import pytest
import typer
from click.testing import Result
from typer.testing import CliRunner

from squadron.cli.commands.review_background import REFUSED_OPTIONS, start_review
from squadron.cli.commands.review_output import OutputMode
from squadron.pipeline.background_review import BackgroundReviewStore, ReviewType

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
        start_review(review_type, ctx)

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
