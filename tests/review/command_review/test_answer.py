"""The command's answer: its schema and what it becomes (slice 957 D3, D8)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from pydantic import ValidationError

from squadron.core.finding_categories import ReviewCategory
from squadron.review.cited_paths import UNVERIFIED_LOCATION
from squadron.review.command_review import answer as answer_module
from squadron.review.command_review.answer import (
    SEVERITIES,
    CommandAnswer,
    CommandFinding,
    CommandSeverity,
    additions_hash,
    answer_schema,
    to_review_findings,
)
from squadron.review.models import ReviewFinding, Severity


def _raw(**overrides: Any) -> dict[str, Any]:
    return {
        "file": "src/a.py",
        "line": 12,
        "summary": "The cache is never cleared. It grows without bound.",
        "failure_scenario": "A long run exhausts memory.",
        "severity": "important",
        "category": "correctness",
    } | overrides


def _map(root: Path, **overrides: Any) -> ReviewFinding:
    return to_review_findings([CommandFinding.model_validate(_raw(**overrides))], root)[0]


def test_every_severity_maps_and_none_gives_fail() -> None:
    assert SEVERITIES == {
        CommandSeverity.IMPORTANT: Severity.CONCERN,
        CommandSeverity.PRE_EXISTING: Severity.CONCERN,
        CommandSeverity.NIT: Severity.NOTE,
    }
    assert set(SEVERITIES) == set(CommandSeverity)


def test_a_finding_becomes_a_review_finding(tmp_path: Path) -> None:
    finding = _map(tmp_path)

    assert finding.severity is Severity.CONCERN
    assert finding.title == "The cache is never cleared."
    assert finding.description == (
        "The cache is never cleared. It grows without bound.\n\nA long run exhausts memory."
    )
    assert finding.location == "src/a.py:12"
    assert finding.category == "correctness"
    assert finding.location_verified is None


@pytest.mark.parametrize(
    ("summary", "title"),
    [
        ("[important] `load` drops rows. More text.", "`load` drops rows."),
        ("[Pre-existing]: Old bug", "Old bug"),
        ("[nit] Typo in a.py", "Typo in a.py"),
        ("[config] is read twice. Really.", "[config] is read twice."),
        ("One sentence with v1.2 in it", "One sentence with v1.2 in it"),
        ("Split over\ntwo lines. Rest.", "Split over two lines."),
        ("Rejects valid input, e.g. an empty list. Rest.", "Rejects valid input, e.g. an empty list."),
        ("Reads twice (i.e. `load`\nruns again). Rest.", "Reads twice (i.e. `load` runs again)."),
        ("Mixes str vs. Path keys. Rest.", "Mixes str vs. Path keys."),
        ("E.g. `a` fails. Rest.", "E.g. `a` fails."),
        ("It leaks TVs. Rest.", "It leaks TVs."),
        ("[nit]", "[nit]"),
    ],
)
def test_the_title_is_the_first_sentence_without_a_tag(
    tmp_path: Path, summary: str, title: str
) -> None:
    finding = _map(tmp_path, summary=summary)

    assert finding.title == title
    assert finding.description.startswith(summary)


@pytest.mark.parametrize(
    ("file", "line", "location"),
    [
        ("src/a.py", None, "src/a.py"),
        ("src/a.py", 0, "src/a.py"),
        ("src/a.py", -3, "src/a.py"),
        ("./src/a.py", 4, "src/a.py:4"),
        ("", 4, UNVERIFIED_LOCATION),
        ("  ", None, UNVERIFIED_LOCATION),
        ("/somewhere/else/a.py", 4, "/somewhere/else/a.py:4"),
    ],
)
def test_locations(tmp_path: Path, file: str, line: int | None, location: str) -> None:
    assert _map(tmp_path, file=file, line=line).location == location


def test_an_absolute_path_inside_the_checkout_becomes_relative(tmp_path: Path) -> None:
    checkout = tmp_path / "real"
    checkout.mkdir()
    link = tmp_path / "link"
    link.symlink_to(checkout)

    assert _map(link, file=f"{checkout}/src/a.py").location == "src/a.py:12"
    assert _map(checkout, file=f"{link}/src/a.py").location == "src/a.py:12"


@pytest.mark.parametrize(
    "finding",
    [
        _raw(severity="critical"),
        _raw(summary=""),
        _raw(category="style"),
        _raw(extra="x"),
        {key: value for key, value in _raw().items() if key != "failure_scenario"},
        {key: value for key, value in _raw().items() if key != "line"},
    ],
    ids=["severity", "empty-summary", "category", "extra", "no-scenario", "no-line"],
)
def test_a_finding_that_breaks_the_schema_is_refused(finding: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        CommandAnswer.model_validate({"diff_read": True, "findings": [finding]})


@pytest.mark.parametrize("answer", [{"findings": []}, {"diff_read": True}])
def test_both_answer_fields_are_required(answer: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        CommandAnswer.model_validate(answer)


def test_the_schema_states_the_vocabularies_and_requires_every_field() -> None:
    schema = answer_schema()
    definitions = schema["$defs"]

    assert definitions["ReviewCategory"]["enum"] == [c.value for c in ReviewCategory]
    assert definitions["CommandSeverity"]["enum"] == [s.value for s in CommandSeverity]
    assert set(definitions["CommandFinding"]["required"]) == set(CommandFinding.model_fields)
    assert schema["additionalProperties"] is False
    assert not [name for name, model in definitions.items() if "description" in model]
    assert schema["properties"]["diff_read"]["description"] == (
        "true only when the diff of the review target was read"
    )


def test_the_additions_hash_follows_the_flags_and_the_schema(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    before = additions_hash()
    assert additions_hash() == before

    with monkeypatch.context() as patched:
        patched.setattr(answer_module, "COMMAND_FLAGS", ("--include-nits",))
        assert additions_hash() != before
    schema = answer_schema()
    del schema["$defs"]["CommandFinding"]["properties"]["line"]
    monkeypatch.setattr(answer_module, "answer_schema", lambda: schema)
    assert additions_hash() != before
