from __future__ import annotations

import pytest

from squadron.cli.commands.refusal import refuse


def test_a_long_message_is_printed_on_one_line_with_brackets_kept(
    capsys: pytest.CaptureFixture[str],
) -> None:
    message = "Retry: sq review pr --from /reviews/" + "x" * 120 + "/pr-1.json [--judge]"

    exit_ = refuse(message)

    assert exit_.exit_code == 1
    assert capsys.readouterr().err == f"{message}\n"
