"""Collect the ``sq`` examples in a document and parse them for real.

Markdown examples come from ``bash`` blocks, HTML ones from the page's visible text.

An example is parsed against the Click command it names, without invoking it, so an unknown
command, an unknown flag or a flag without its value is an error that names the example.
"""

from __future__ import annotations

import re
import shlex
from html.parser import HTMLParser

import typer
from typer.core import TyperCommand, TyperGroup
from typer.main import get_command

from squadron.cli.app import app

_BASH_FENCE_RE = re.compile(r"```bash(?:[^\S\r\n]+[^\n]*)?\r?\n(.*?)```", re.DOTALL)


def extract_examples(text: str, prefixes: tuple[str, ...]) -> list[str]:
    """Every line starting with one of ``prefixes`` inside a ```bash fence.

    Lenient: tolerates a leading `$ ` prompt, a trailing `#` comment, and joins a
    line ending in `\\` with the line that follows (a wrapped example).
    """
    examples: list[str] = []
    for block in _BASH_FENCE_RE.findall(text):
        lines = block.splitlines()
        i = 0
        while i < len(lines):
            line = lines[i].strip()
            if line.startswith("$ "):
                line = line[2:].strip()
            joined = line
            while joined.endswith("\\") and i + 1 < len(lines):
                i += 1
                continuation = lines[i].strip()
                joined = joined[:-1].rstrip() + " " + continuation
            # Strip a trailing comment, but not a `#` that is part of a target
            # like `owner/repo#116` — only a comment preceded by whitespace.
            joined = re.sub(r"(?<=\s)#.*$", "", joined).rstrip()
            if joined.startswith(prefixes):
                examples.append(joined)
            i += 1
    return examples


class _VisibleText(HTMLParser):
    """Each run of text between two tags, without the page's styles and scripts."""

    _HIDDEN = ("style", "script")

    def __init__(self) -> None:
        super().__init__()
        self.runs: list[str] = []
        self._hidden = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self._hidden = tag in self._HIDDEN

    def handle_endtag(self, tag: str) -> None:
        self._hidden = False

    def handle_data(self, data: str) -> None:
        if not self._hidden:
            self.runs.append(data)


def extract_html_examples(html: str) -> list[str]:
    """Every ``sq`` command in an HTML page's text, one per line or between ``·`` marks."""
    parser = _VisibleText()
    parser.feed(html)
    parser.close()
    pieces = (piece.strip() for run in parser.runs for piece in re.split(r"[\n·]", run))
    return [piece for piece in pieces if re.match(r"sq\s", piece)]


def _resolve_command(example: str) -> tuple[TyperCommand | TyperGroup, list[str]]:
    """The Click command an example names, at any depth, and its remaining arguments.

    Click accepts two mistakes when it only parses, so they are refused here: a word that is
    no subcommand of the group before it, and a group that needs a subcommand and has none.
    """
    program, *args = shlex.split(example)
    if program != "sq":
        raise AssertionError(f"example does not start with sq: {example!r}")
    command: TyperCommand | TyperGroup = get_command(app)
    while isinstance(command, TyperGroup) and args and args[0] in command.commands:
        command = command.commands[args.pop(0)]
    if isinstance(command, TyperGroup):
        if args and not args[0].startswith("-"):
            raise AssertionError(f"example names no command {args[0]!r}: {example!r}")
        if not args and not command.invoke_without_command:
            raise AssertionError(f"example needs a subcommand: {example!r}")
    return command, args


def parse_example(example: str) -> None:
    """Parse one example against the real command; raise ``AssertionError`` naming it."""
    command, args = _resolve_command(example)
    try:
        with command.make_context("test", args):
            pass
    except typer.TyperException as exc:
        raise AssertionError(f"example failed to parse: {example!r} ({exc})") from exc
