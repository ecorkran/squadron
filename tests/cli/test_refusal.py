from __future__ import annotations

import pytest

from squadron.cli.background.start_failure import StartFailure
from squadron.cli.commands.refusal import refuse
from squadron.pipeline.start_failure_kind import StartFailureKind


def test_a_long_message_is_printed_on_one_line_with_brackets_kept(
    capsys: pytest.CaptureFixture[str],
) -> None:
    message = "Retry: sq review pr --from /reviews/" + "x" * 120 + "/pr-1.json [--judge]"

    exit_ = refuse(message)

    assert exit_.exit_code == 1
    assert capsys.readouterr().err == f"{message}\n"


def test_a_kind_makes_it_a_failed_start_with_the_same_text(capsys: pytest.CaptureFixture[str]) -> None:
    exit_ = refuse("--judge requires --post", StartFailureKind.INVALID_PARAMETER)

    assert isinstance(exit_, StartFailure)
    assert (exit_.exit_code, exit_.kind) == (1, StartFailureKind.INVALID_PARAMETER)
    assert exit_.message == "--judge requires --post"
    assert capsys.readouterr().err == "--judge requires --post\n"
