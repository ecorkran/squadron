"""The command text that continues a run (slice 481 D3)."""

from __future__ import annotations

from squadron.pipeline.resume_command import resume_command


def test_a_plain_resume_names_the_run() -> None:
    assert resume_command("run-1") == "sq run --resume run-1"


def test_an_argument_follows_the_run_id() -> None:
    assert resume_command("run-1", "--decision accept") == "sq run --resume run-1 --decision accept"
