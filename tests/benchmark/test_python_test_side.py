"""The test-side classifier: testpaths when configured, default dirs and patterns (slice 422 D3)."""

from __future__ import annotations

import logging

import pytest

from squadron.benchmark.python_test_side import is_test_side, is_test_source
from squadron.benchmark.python_tree_files import HarnessFailure

TESTPATHS_TEXT = '[tool.pytest.ini_options]\ntestpaths = ["checks", "more/specs"]\n'


@pytest.mark.parametrize(
    ("path", "expected"),
    [
        ("tests/test_a.py", True),
        ("tests/data/case.json", True),
        ("test/helper.py", True),
        ("pkg/tests/inner/test_b.py", True),
        ("src/pkg/test_widget.py", True),
        ("src/pkg/widget_test.py", True),
        ("conftest.py", True),
        ("src/pkg/widget.py", False),
        ("docs/testing.md", False),
        ("src/latest/mod.py", False),
    ],
)
def test_default_rules_without_testpaths(path: str, expected: bool) -> None:
    assert is_test_side(None, path) is expected
    assert is_test_side("[project]\nname = 'x'\n", path) is expected


@pytest.mark.parametrize(
    ("path", "expected"),
    [
        ("checks/test_a.py", True),
        ("checks/helpers/util.py", True),
        ("more/specs/test_b.py", True),
        ("tests/test_a.py", False),
        ("conftest.py", False),
        ("checks_extra/test_c.py", False),
    ],
)
def test_testpaths_replace_the_defaults(path: str, expected: bool) -> None:
    assert is_test_side(TESTPATHS_TEXT, path) is expected


def test_testpaths_as_a_space_separated_string() -> None:
    text = '[tool.pytest.ini_options]\ntestpaths = "checks specs"\n'
    assert is_test_side(text, "specs/test_x.py") is True
    assert is_test_side(text, "tests/test_x.py") is False


def test_an_unparsable_pyproject_is_a_harness_failure(caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.ERROR), pytest.raises(HarnessFailure, match="does not parse"):
        is_test_side("[broken", "tests/test_a.py")
    assert "does not parse" in caplog.text


def test_test_source_is_python_files_only() -> None:
    assert is_test_source("tests/test_a.py") is True
    assert is_test_source("tests/data.json") is False
