"""What the tests of a command review share: a real repository and edited streams."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from claude_agent_sdk import Message

from squadron.core.models import Effort
from squadron.providers.sdk.command_answer import STRUCTURED_OUTPUT_TOOL
from squadron.review.command_review.run import run_command_review
from squadron.review.models import ReviewResult
from squadron.review.templates import ReviewTemplate, get_template, load_all_templates
from tests.conftest import run_test_git
from tests.providers.sdk.command_streams import CommandStream, parse_stream, raw_stream

#: The range every test reviews.
RANGE = "HEAD~1..HEAD"
MODEL = "claude-sonnet-5-6"
#: What the recorded good stream cites: ``totals.py``, line 5.
CITED_FILE = "totals.py"

#: The shipped recipe whose one reviewer runs the command, and the alias it runs on.
RECIPE = "claude-code-review"
REVIEWER = "sonnet-high"
#: The start of the review file's line about a command run (D8).
RAN_LINE = f"> `{REVIEWER}` ran Claude Code's `/code-review` at high effort on {MODEL} (Claude Code "
#: Lines in the file ``commit_one_line_change`` edits; the last is far from the edited one.
FILE_LINES = 60

_TOTALS = "".join(f"line_{n} = {n}\n" for n in range(1, 21))


def commit_files(repo: Path, *paths: str) -> None:
    """One commit that writes each of *paths*."""
    for relative in paths:
        path = repo / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(_TOTALS)
    run_test_git(repo, "add", "-A")
    run_test_git(repo, "commit", "-q", "-m", "change")


def commit_one_line_change(repo: Path) -> None:
    """``CITED_FILE`` as it was, then a commit that changes only the line the stream cites."""
    path = repo / CITED_FILE
    lines = [f"line_{n} = {n}" for n in range(1, FILE_LINES + 1)]
    for changed in ("line_5 = 5", "line_5 = 50"):
        lines[4] = changed
        path.write_text("\n".join(lines) + "\n")
        run_test_git(repo, "add", "-A")
        run_test_git(repo, "commit", "-q", "-m", "edit")


def write_python_rule(directory: Path) -> Path:
    """A rules directory with one rule file for Python, in *directory*."""
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "python.md").write_text("---\npaths: ['**/*.py']\n---\nUse tabs everywhere.\n")
    return directory


def code_template() -> ReviewTemplate:
    load_all_templates()
    template = get_template("code")
    assert template is not None
    return template


async def review(repo: Path, inputs: dict[str, str] | None = None, **options: Any) -> ReviewResult:
    """``run_command_review`` of ``RANGE`` in *repo*, as the recipe runner calls it."""
    call: dict[str, Any] = {"profile": "sdk", "model": MODEL, "effort": Effort.high} | options
    return await run_command_review(
        code_template(), {"diff": RANGE, "cwd": str(repo), **(inputs or {})}, **call
    )


def _answer_input(raw: list[dict[str, Any]]) -> dict[str, Any]:
    """The input of the stream's one answering call, to edit in place."""
    for message in raw:
        if message["type"] == "assistant":
            for block in message["message"]["content"]:
                if block.get("name") == STRUCTURED_OUTPUT_TOOL:
                    return block["input"]
    raise AssertionError("the stream has no answering call")


def finding(**fields: Any) -> dict[str, Any]:
    """One finding as the command writes it, on a line of ``CITED_FILE``."""
    return {
        "file": CITED_FILE,
        "line": 5,
        "summary": "It crashes on an empty list. Restore the guard.",
        "failure_scenario": "average([]) raises.",
        "severity": "important",
        "category": "correctness",
    } | fields


def answered(*, tools: bool = True, **answer: Any) -> list[Message]:
    """The good stream with keys of its answer replaced; without its tool calls when not *tools*."""
    raw = raw_stream(CommandStream.GOOD)
    _answer_input(raw).update(answer)
    return parse_stream(raw if tools else [m for m in raw if not _is_tool_use(m)])


def _is_tool_use(message: dict[str, Any]) -> bool:
    if message["type"] not in ("assistant", "user"):
        return False
    return any(
        block["type"] == "tool_use" and block["name"] != STRUCTURED_OUTPUT_TOOL
        for block in message["message"]["content"]
    )
