"""The arguments and schemas every tool shares (slice 483 D3)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import pytest
from pydantic import ValidationError

from squadron.mcp_server.tool_spec import (
    Directory,
    OneOf,
    RunId,
    ToolArguments,
    ToolErrorKind,
    input_schema,
    output_schema,
)
from squadron.pipeline.start_failure_kind import StartFailureKind
from squadron.review.outcomes.vocabulary import ANSWERABLE_OUTCOMES, AuthorOutcome


class _Arguments(ToolArguments):
    directory: Directory
    run_id: RunId = "run-1"
    outcome: Annotated[AuthorOutcome, OneOf(ANSWERABLE_OUTCOMES)] = AuthorOutcome.FIXED


def _refused(**arguments: object) -> str:
    with pytest.raises(ValidationError) as caught:
        _Arguments.model_validate(arguments)
    (error,) = caught.value.errors()
    return f"{error['loc'][0]}: {error['msg']}"


def test_the_directory_must_exist_and_be_absolute(tmp_path: Path) -> None:
    file = tmp_path / "file"
    file.write_text("x")
    assert _Arguments(directory=tmp_path).directory == tmp_path
    assert "directory: " in (message := _refused(directory="here")) and "absolute" in message
    for path in (tmp_path / "missing", file):
        message = _refused(directory=str(path))
        assert message.startswith("directory: ") and "not an existing directory" in message


def test_an_unknown_key_is_refused(tmp_path: Path) -> None:
    assert _refused(directory=str(tmp_path), colour="red").startswith("colour: ")


def test_a_run_id_must_be_one(tmp_path: Path) -> None:
    message = _refused(directory=str(tmp_path), run_id="../x")
    assert message.startswith("run_id: ") and "invalid run id" in message


def test_a_closed_set_takes_its_members_only(tmp_path: Path) -> None:
    message = _refused(directory=str(tmp_path), outcome="unanswered")
    assert "must be one of fixed, wrong, intended, not-worth-fixing" in message
    assert _refused(directory=str(tmp_path), outcome="other").startswith("outcome: ")


def test_the_argument_schema_has_no_reference() -> None:
    schema = input_schema(_Arguments)
    assert "$ref" not in json.dumps(schema)
    properties = schema["properties"]
    assert isinstance(properties, dict)
    assert properties["outcome"]["enum"] == [outcome.value for outcome in ANSWERABLE_OUTCOMES]
    assert (schema["required"], schema["additionalProperties"]) == (["directory"], False)


def test_the_output_schema_declares_keys_and_stays_open() -> None:
    assert output_schema(["runs", "omitted"]) == {
        "type": "object",
        "properties": {"runs": {}, "omitted": {}},
        "additionalProperties": True,
    }


def test_no_kind_is_defined_twice() -> None:
    assert not {kind.value for kind in ToolErrorKind} & {kind.value for kind in StartFailureKind}
