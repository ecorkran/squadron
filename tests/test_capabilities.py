"""Tests for the capability file's loader (slice 480 D1, D3)."""

from __future__ import annotations

from pathlib import Path

import pytest
from pydantic import ValidationError

from squadron.capabilities import MAX_SENTENCE_LENGTH, load_capabilities

_EXPECTED_NAMES = [
    "review-work",
    "run-pipeline",
    "watch-run",
    "hand-off-session",
    "open-pull-request",
    "onboard-project",
    "describe-project",
    "report-usage",
    "compare-document-writers",
    "compare-code-writers",
    "analyze-codebase",
    "check-setup",
]


def _entry(
    name: str = "first",
    does: str = "Does it.",
    use_when: str = "Use when needed.",
    commands: str = '["sq one"]',
) -> str:
    return (
        f'[[capability]]\nname = "{name}"\ndoes = "{does}"\n'
        f'use_when = "{use_when}"\ncommands = {commands}\n'
    )


def _tools(**sentences: str) -> str:
    return "[capability.tools]\n" + "".join(f'{k} = "{v}"\n' for k, v in sentences.items())


_EXEMPT = '[[exempt]]\ncommand = "/analysis:two"\nreason = "Because."\n'


def _write(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "made-up.toml"
    path.write_text(text)
    return path


def test_the_shipped_file_loads() -> None:
    catalog = load_capabilities()
    assert [capability.name for capability in catalog.capabilities] == _EXPECTED_NAMES
    assert [entry.command for entry in catalog.exempt] == [
        "/analysis:tech-debt-audit",
        "/analysis:understand",
    ]


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        pytest.param("[[capability]\n", "Could not parse", id="invalid-toml"),
        pytest.param("", "capability", id="no-capabilities"),
        pytest.param(_entry() + 'color = "red"\n', "'first': color", id="unknown-key"),
        pytest.param(_entry() + "[other]\nx = 1\n", "other", id="unknown-table"),
        pytest.param(
            _EXEMPT + 'why = "x"\n' + _entry(), "'/analysis:two': why", id="unknown-exempt-key"
        ),
        pytest.param(
            '[[capability]]\nname = "first"\ndoes = "Does it."\ncommands = ["sq one"]\n',
            "'first': use_when",
            id="missing-key",
        ),
        pytest.param(_entry() + _entry(name=""), "entry 2: name", id="empty-name"),
        pytest.param(_entry(does=""), "'first': does", id="empty-sentence"),
        pytest.param(_entry(use_when="  "), "'first': use_when", id="blank-sentence"),
        pytest.param(_entry(commands="[]"), "'first': commands", id="no-commands"),
        pytest.param(_entry(commands='["sq one", " "]'), "'first': commands", id="blank-command"),
        pytest.param(
            _entry() + '[[exempt]]\ncommand = "/analysis:two"\nreason = ""\n',
            "'/analysis:two': reason",
            id="empty-reason",
        ),
        pytest.param(_entry() + _entry(commands='["sq two"]'), "'first'", id="repeated-name"),
        pytest.param(_entry(commands='["sq one", "sq one"]'), "'sq one'", id="twice-in-one"),
        pytest.param(_entry() + _entry(name="second"), "'sq one'", id="twice-in-two"),
        pytest.param(
            _entry(commands='["/analysis:two"]') + _EXEMPT, "'/analysis:two'", id="listed-and-exempt"
        ),
        pytest.param(_entry() + 'tools = "one"\n', "'first': tools", id="tools-not-a-table"),
        pytest.param(_entry() + _tools(one=" "), "'first': tools: ", id="blank-tool-sentence"),
        pytest.param(_entry() + _tools(one="x" * 101), "tool 'one'", id="tool-sentence-too-long"),
        pytest.param(_entry() + "tools = {one = 1}\n", "tool 'one'", id="tool-sentence-not-text"),
        pytest.param(_entry() + 'tools = {" " = "x"}\n', "tool ' '", id="blank-tool-name"),
        pytest.param(
            _entry() + 'tools = {one = "a", one = "b"}\n', "Could not parse", id="tool-twice-in-one"
        ),
        pytest.param(
            _entry() + _tools(one="a") + _entry(name="second", commands='["sq two"]') + _tools(one="b"),
            "tool 'one' is listed more than once",
            id="tool-twice-in-two",
        ),
        pytest.param(_entry(does="x" * 101), "'first': does", id="does-too-long"),
        pytest.param(_entry(use_when="x" * 101), "'first': use_when", id="use-when-too-long"),
    ],
)
def test_an_invalid_file_is_refused(tmp_path: Path, text: str, expected: str) -> None:
    path = _write(tmp_path, text)
    with pytest.raises(ValueError) as exc_info:
        load_capabilities(path)
    message = str(exc_info.value)
    assert str(path) in message
    assert expected in message.replace(str(path), "")


def test_a_sentence_at_the_limit_loads(tmp_path: Path) -> None:
    sentence = "x" * 100
    assert MAX_SENTENCE_LENGTH == 100
    catalog = load_capabilities(_write(tmp_path, _entry(does=sentence, use_when=sentence)))
    assert catalog.capabilities[0].does == sentence


def test_tools_load_as_frozen_entries(tmp_path: Path) -> None:
    text = _entry() + _tools(one="Does one.", two="x" * 100)
    text += _entry(name="second", commands='["sq two"]')
    first, second = load_capabilities(_write(tmp_path, text)).capabilities
    assert [(tool.name, tool.sentence) for tool in first.tools] == [
        ("one", "Does one."),
        ("two", "x" * 100),
    ]
    assert second.tools == ()
    with pytest.raises(ValidationError):
        first.tools[0].sentence = "Something else."  # type: ignore[misc]


def test_the_catalog_cannot_be_changed() -> None:
    catalog = load_capabilities()
    with pytest.raises(ValidationError):
        catalog.exempt = ()  # type: ignore[misc]
    with pytest.raises(ValidationError):
        catalog.capabilities[0].does = "Something else."  # type: ignore[misc]
    assert isinstance(catalog.capabilities, tuple)
    assert isinstance(catalog.capabilities[0].commands, tuple)


def test_a_changed_copy_leaves_the_original_alone() -> None:
    catalog = load_capabilities()
    first = catalog.capabilities[0]
    changed = catalog.model_copy(
        update={
            "capabilities": (
                first.model_copy(update={"does": "Changed."}),
                *catalog.capabilities[1:],
            )
        }
    )
    assert changed.capabilities[0].does == "Changed."
    assert catalog.capabilities[0].does == first.does != "Changed."
