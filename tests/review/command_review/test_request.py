"""The ``/code-review`` command line (slice 957 D5, D6)."""

from __future__ import annotations

import pytest

from squadron.core.models import Effort
from squadron.integrations.context_forge import DOCS_ROOT
from squadron.review.command_review.request import (
    COMMAND_FLAGS,
    EARLIER_FINDINGS_INSTRUCTION,
    LAST_SENTENCE,
    LATER_ROUND_INSTRUCTION,
    RULING_INSTRUCTION,
    command_exclusions,
    command_line,
)
from squadron.review.rounds.earlier import NO_EARLIER_FINDINGS

_RANGE = "main...HEAD"
_PREFIX = (
    "/code-review high --max-findings all --include-nits --include-pre-existing "
    "main...HEAD -- . :!*.md :!uv.lock"
)


def _line(earlier_findings: str | None = None, ruling: str | None = None) -> str:
    return command_line(
        effort=Effort.high,
        diff_range=_RANGE,
        exclusions=["*.md", "uv.lock"],
        earlier_findings=earlier_findings,
        ruling=ruling,
    )


def test_a_first_round_has_no_added_text() -> None:
    assert _line() == _PREFIX


def test_a_later_round_adds_the_instruction_and_the_numbered_findings() -> None:
    line = _line("- [concern] a.py:3 — first\n- [fail] b.py:9 — second")

    assert line == (
        f"{_PREFIX} {LATER_ROUND_INSTRUCTION} {EARLIER_FINDINGS_INSTRUCTION} "
        "(1) - [concern] a.py:3 — first (2) - [fail] b.py:9 — second "
        f"{LAST_SENTENCE}"
    )


def test_a_later_round_with_no_earlier_finding_keeps_the_instruction() -> None:
    assert _line(NO_EARLIER_FINDINGS) == f"{_PREFIX} {LATER_ROUND_INSTRUCTION} {LAST_SENTENCE}"


def test_a_ruling_alone() -> None:
    assert _line(ruling="Keep the\ncache.") == (
        f"{_PREFIX} {RULING_INSTRUCTION} Keep the cache. {LAST_SENTENCE}"
    )


def test_earlier_findings_come_before_the_ruling() -> None:
    line = _line("- [concern] a.py:3 — first", "Keep the cache.")

    order = [LATER_ROUND_INSTRUCTION, "(1) - [concern]", RULING_INSTRUCTION, LAST_SENTENCE]
    positions = [line.index(text) for text in order]
    assert positions == sorted(positions)
    assert line.endswith(LAST_SENTENCE)
    assert "\n" not in line


def test_added_text_holds_no_flag_and_no_backtick() -> None:
    line = _line("- [concern] a.py:3 — `--fix` is ignored\n- [concern] a.py:4 — a --- rule")

    added = line.removeprefix(_PREFIX)
    assert "--" not in added
    assert "`" not in added
    assert "'-\u200b-fix' is ignored" in added
    assert "a -\u200b-\u200b- rule" in added


def test_flags_come_before_the_range_and_only_the_separator_after_it() -> None:
    line = _line("- [concern] a.py:3 — --comment --fix", "Drop --post.")

    before, after = line.split(f" {_RANGE} ")
    assert all(flag in before for flag in COMMAND_FLAGS)
    assert after.count("--") == 1
    assert after.startswith("-- . ")


@pytest.mark.parametrize("effort", [None, Effort.none])
def test_an_effort_is_required(effort: Effort | None) -> None:
    with pytest.raises(ValueError, match="needs an effort level"):
        command_line(effort=effort, diff_range=_RANGE, exclusions=[])


def test_config_formats_are_reviewed_and_documents_are_not() -> None:
    template = ["*.md", "*.yaml", "*.yml", "*.toml", "*.json", "uv.lock"]

    assert command_exclusions(template, exclude_docs=False) == ["*.md", "uv.lock"]
    assert command_exclusions(template, exclude_docs=True) == ["*.md", "uv.lock", DOCS_ROOT]
    assert command_exclusions(None, exclude_docs=False) == []
