"""Every ``sq`` command on the printed cheat sheet still exists, with the options it shows."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from tests.docs.doc_examples import extract_html_examples, parse_example

_CHEAT_SHEET = Path(__file__).parents[2] / "docs" / "CHEATSHEET.html"


def test_every_command_on_the_page_is_collected() -> None:
    """One written where the extractor does not look would otherwise go unchecked."""
    html = _CHEAT_SHEET.read_text(encoding="utf-8")
    written = re.findall(r"\bsq\s+[a-z]", html)
    assert written
    assert len(extract_html_examples(html)) == len(written)


def test_every_command_parses_against_the_real_command() -> None:
    for example in extract_html_examples(_CHEAT_SHEET.read_text(encoding="utf-8")):
        parse_example(example)


def test_commands_are_read_from_blocks_inline_code_and_separated_lists() -> None:
    html = (
        "<style>sq hidden</style><pre>sq setup\nsq run P4 175</pre>"
        "<li><code>sq doctor -v</code> checks setup.</li>"
        "<p>cf status · sq review code 175 --model &lt;alias&gt; · sq runs list</p>"
    )
    assert extract_html_examples(html) == [
        "sq setup",
        "sq run P4 175",
        "sq doctor -v",
        "sq review code 175 --model <alias>",
        "sq runs list",
    ]


def test_a_removed_command_fails_naming_it() -> None:
    """The command the page had when it was contributed, gone from the CLI by then."""
    (example,) = extract_html_examples("<pre>sq review resolve path/to/review.md</pre>")
    with pytest.raises(AssertionError, match="sq review resolve"):
        parse_example(example)
