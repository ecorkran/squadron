"""A parent-conflict ruling in the revise prompt (slice 438 D7)."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest

from squadron.pipeline.actions import ActionType
from squadron.pipeline.actions.dispatch import DispatchAction
from squadron.pipeline.actions.findings_block import findings_block
from squadron.pipeline.control_params import OVERRIDE_INSTRUCTIONS, PARENT_CONFLICT_RULING
from squadron.pipeline.models import ActionResult
from tests.pipeline.actions.dispatch_helpers import DISPATCH_MODULE, make_context
from tests.pipeline.conftest import below_step_notice

_PARENT = "docs/arch.md"
_RULING = "The parent wins."
_HEADING = "--- Project Manager's ruling on a parent conflict ---"


def _review(conflicts_with: str | None = _PARENT) -> ActionResult:
    return ActionResult(
        success=True,
        action_type=ActionType.REVIEW,
        outputs={"input_file": "docs/design.md"},
        verdict="FAIL",
        findings=[
            {
                "severity": "fail",
                "summary": "Cost cap",
                "location": "docs/design.md:1",
                "conflicts_with": conflicts_with,
            },
            {"severity": "concern", "summary": "Naming", "conflicts_with": None},
        ],
    )


@pytest.fixture(autouse=True)
def _project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The dispatch runs in a project holding the parent file and one other file."""
    (tmp_path / "docs").mkdir()
    for name in (_PARENT, "docs/other.md"):
        (tmp_path / name).write_text("# Doc\n", encoding="utf-8")
    monkeypatch.chdir(tmp_path)


def _prompt(review: ActionResult | None = None, **params: object) -> str:
    context = make_context(
        params={"feedback": "review", **params},
        prior_outputs={"r:review-0": review or _review()},
        cwd=str(Path.cwd()),
    )
    return below_step_notice(DispatchAction()._resolve_prompt(context).text)  # pyright: ignore[reportPrivateUsage]


@pytest.fixture(autouse=True)
def _today(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(f"{DISPATCH_MODULE}._utc_today", lambda: date(2031, 2, 3))


def test_the_findings_block_names_the_conflicting_file() -> None:
    block = findings_block(_review())

    assert f"- [fail] Cost cap (docs/design.md:1) — conflicts with {_PARENT}\n" in block
    assert "- [concern] Naming\n" in block


def test_a_ruling_leads_the_prompt_and_asks_for_it_to_be_recorded() -> None:
    prompt = _prompt(**{PARENT_CONFLICT_RULING: _RULING})

    block, _, rest = prompt.partition("--- End ruling ---\n\n")
    assert block.startswith(f"{_HEADING}\n{_RULING}\n")
    assert f"Conflicting file(s): {_PARENT}\n" in block
    assert "Date: 20310203\n" in block
    assert "Record this ruling in the document as a decision" in block
    assert rest == _prompt()


def test_a_ruling_goes_ahead_of_checkpoint_instructions() -> None:
    prompt = _prompt(**{PARENT_CONFLICT_RULING: _RULING, OVERRIDE_INSTRUCTIONS: "Be brief."})

    assert prompt.startswith(_HEADING)
    assert prompt.index("--- End ruling ---") < prompt.index("Be brief.")


def test_a_review_naming_no_file_lists_none() -> None:
    prompt = _prompt(_review(conflicts_with=None), **{PARENT_CONFLICT_RULING: _RULING})

    assert prompt.startswith(_HEADING)
    assert "Conflicting file(s):" not in prompt


def test_a_ruling_names_only_the_files_of_pausing_findings() -> None:
    review = _review()
    review.findings += [
        {"severity": "concern", "summary": "Aside", "conflicts_with": "docs/other.md"},
        {"severity": "fail", "summary": "Typo", "conflicts_with": "docs/gone.md"},
    ]

    prompt = _prompt(review, **{PARENT_CONFLICT_RULING: _RULING})

    assert f"Conflicting file(s): {_PARENT}\n" in prompt


@pytest.mark.parametrize("params", [{}, {PARENT_CONFLICT_RULING: ""}], ids=["absent", "empty"])
def test_without_a_ruling_the_prompt_is_unchanged(params: dict[str, object]) -> None:
    prompt = _prompt(**params)

    assert prompt.startswith("Address the following findings")
    assert "ruling" not in prompt.lower()
