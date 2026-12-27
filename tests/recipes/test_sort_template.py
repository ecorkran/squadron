"""``sort-findings`` is the prompt that was measured (slice 390, D2)."""

from __future__ import annotations

from pathlib import Path

from squadron.data import data_dir
from squadron.review.templates import load_template

_REPO = Path(__file__).resolve().parents[2]
_MEASURED = (
    _REPO / "project-documents/user/reference/review-recall-results/20261122-martian" / "triage4.yaml"
)


def test_the_shipped_prompt_is_the_measured_one() -> None:
    shipped = load_template(data_dir() / "templates" / "sort-findings.yaml")
    measured = load_template(_MEASURED)

    assert shipped.name == "sort-findings"
    assert shipped.system_prompt == measured.system_prompt
    assert shipped.prompt_template == measured.prompt_template
    assert shipped.required_inputs == measured.required_inputs
    assert shipped.optional_inputs == measured.optional_inputs
    assert shipped.allowed_tools == measured.allowed_tools
    assert shipped.setting_sources == measured.setting_sources
    assert shipped.model is None
