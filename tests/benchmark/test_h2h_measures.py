"""The head-to-head report's snapshot values: a count exists only when it was measured."""

from __future__ import annotations

from squadron.benchmark.h2h_measures import FUNCTIONS_OVER_LIMIT, snapshot_values
from squadron.metrology.snapshot_models import (
    CodeSnapshot,
    FunctionOverLimit,
    SnapshotMetric,
    SourceLanguage,
)
from tests.metrology.snapshot.builders import make_code_snapshot, present


def _snapshot(limit: int | None, over: int) -> CodeSnapshot:
    rows = [
        FunctionOverLimit(path="src/app.py", qualified_name=f"f{n}", start_line=n + 1, length=99)
        for n in range(over)
    ]
    measured = present(SnapshotMetric.FUNCTION_LENGTH, SourceLanguage.PYTHON).model_copy(
        update={"limit": limit, "over_limit": rows}
    )
    snapshot = make_code_snapshot()
    section = snapshot.languages[0]
    others = [m for m in section.measurements if m.metric is not SnapshotMetric.FUNCTION_LENGTH]
    section = section.model_copy(update={"measurements": [*others, measured]})
    return snapshot.model_copy(update={"languages": [section]})


def test_functions_over_limit_is_not_measured_when_the_project_declares_no_limit() -> None:
    assert FUNCTIONS_OVER_LIMIT not in snapshot_values(_snapshot(limit=None, over=0))


def test_functions_over_limit_counts_the_rows_when_a_limit_is_declared() -> None:
    assert snapshot_values(_snapshot(limit=50, over=2))[FUNCTIONS_OVER_LIMIT] == 2
