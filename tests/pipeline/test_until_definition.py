"""The ``--until`` definition transform (slice 428 D5)."""

from __future__ import annotations

import pytest

from squadron.pipeline.control_params import RUN_UNTIL
from squadron.pipeline.loader import load_pipeline
from squadron.pipeline.until import UntilError, narrow_until_for_params, until_definition


def _names(definition_name: str = "P6") -> list[str]:
    return [step.name for step in load_pipeline(definition_name).steps]


def test_p6_until_revise_code_keeps_the_first_four_steps() -> None:
    kept = until_definition(load_pipeline("P6"), "revise-code")

    assert [step.name for step in kept.steps] == [
        "branch-0",
        "implement-1",
        "close-out",
        "revise-code",
    ]


def test_until_the_last_step_keeps_every_step() -> None:
    names = _names()

    assert [step.name for step in until_definition(load_pipeline("P6"), names[-1]).steps] == names


def test_the_input_definition_is_not_mutated() -> None:
    definition = load_pipeline("P6")
    before = [step.name for step in definition.steps]

    until_definition(definition, "revise-code")

    assert [step.name for step in definition.steps] == before


@pytest.mark.parametrize("name", ["no-such-step", "review"])
def test_an_unknown_or_loop_body_name_is_refused_naming_it(name: str) -> None:
    # "review" is the step inside revise-code's loop body: not a place a run can stop.
    assert name not in _names()

    with pytest.raises(UntilError) as caught:
        until_definition(load_pipeline("P6"), name)

    message = str(caught.value)
    assert name in message
    assert "revise-code" in message  # the top-level names are listed


def test_params_without_the_key_leave_the_definition_unchanged() -> None:
    definition = load_pipeline("P6")

    assert narrow_until_for_params(definition, {"slice": "1"}) is definition


def test_params_with_the_key_narrow_the_definition() -> None:
    narrowed = narrow_until_for_params(load_pipeline("P6"), {RUN_UNTIL: "close-out"})

    assert [step.name for step in narrowed.steps] == ["branch-0", "implement-1", "close-out"]
