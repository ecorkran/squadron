"""The server's ``instructions`` (483 D8, 484 D9). The process test shows that clients get them."""

from __future__ import annotations

import re

import pytest

from squadron.capabilities import load_capabilities
from squadron.mcp_server.instructions import INTRODUCED_CAPABILITIES, build_instructions
from squadron.mcp_server.server import TOOLS

#: Clients cut longer text.
_LIMIT = 2_000
#: The names in the text that are no tools: keys and values of a run document, and a config key.
_NO_TOOLS = {
    "confine_signals",
    "has_pause_command",
    "resume_options",
    "needs_terminal",
    "unfinished_pause",
    "cost_cap",
}


@pytest.fixture
def text() -> str:
    return build_instructions(load_capabilities())


def test_they_are_short_enough(text: str) -> None:
    assert len(text) < _LIMIT


def test_they_open_with_what_the_server_does(text: str) -> None:
    capabilities = {each.name: each for each in load_capabilities().capabilities}
    for name in INTRODUCED_CAPABILITIES:
        assert f"{capabilities[name].does} {capabilities[name].use_when}\n" in text


def test_they_name_reviews_and_how_to_follow_one(text: str) -> None:
    assert "review-work" in INTRODUCED_CAPABILITIES
    assert "reviews" in text.splitlines()[0]
    assert "Follow a review with check_run too, then read its file with read_review." in text
    assert "A review never pauses and cannot be resumed: start it again." in text


def test_they_say_which_pauses_to_leave_alone(text: str) -> None:
    rules = " ".join(text.split()).split("- has_pause_command is ")[1:]
    handled, unknown, own = rules
    assert handled.startswith("true: ") and "Leave it" in handled and "do not answer it" in handled
    assert unknown.startswith("null: ") and "do not answer it" in unknown
    assert own.startswith("false: ") and "resume_options" in own


def test_they_say_what_to_do_with_an_option_that_cannot_run_here(text: str) -> None:
    (rule,) = [line for line in text.splitlines() if "--flagged" in line]
    assert "needs_terminal" in rule
    assert "give the user its command" in rule


def test_every_tool_they_name_is_published(text: str) -> None:
    published = {tool.name for tool in TOOLS}
    named = set(re.findall(r"[a-z]+(?:_[a-z]+)+", text))
    assert named & published >= {"list_pipelines", "start_pipeline", "check_run", "list_runs"}
    assert named - published == _NO_TOOLS


def test_a_missing_capability_stops_the_server() -> None:
    catalog = load_capabilities()
    kept = tuple(each for each in catalog.capabilities if each.name != "report-usage")
    with pytest.raises(ValueError, match="no capability report-usage"):
        build_instructions(catalog.model_copy(update={"capabilities": kept}))
