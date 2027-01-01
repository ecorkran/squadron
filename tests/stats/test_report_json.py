"""The usage reports as JSON-ready data (slice 483)."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

from squadron.core.usage import CostBasis, TokenUsage, UsageRecord
from squadron.stats.report_json import reviews_report_json, run_report_json
from squadron.stats.reviews_report import ReviewsUsageReport, ReviewUsageRow
from squadron.stats.usage_report import ActionUsageRow, RunUsageReport, usage_totals

_STARTED = datetime(2026, 12, 25, 10, 0, tzinfo=UTC)
_TOTALS = {
    "turns": 2,
    "tokens": {
        "prompt": 100,
        "cached": None,
        "cache_write": None,
        "completion": 10,
        "reasoning": None,
    },
    "cost_usd": 0.5,
    "priced": 1,
}


def _record(cost: float | None = 0.5) -> UsageRecord:
    return UsageRecord(
        model="m",
        alias=None,
        profile="sdk",
        effort=None,
        turns=2,
        duration_seconds=3.0,
        usage=TokenUsage(prompt=100, completion=10),
        cost_usd=cost,
        cost_basis=None if cost is None else CostBasis.PROVIDER,
    )


def test_run_report_with_a_row_without_usage_and_an_unreadable_one() -> None:
    record = _record()
    report = RunUsageReport(
        run_id="run-1",
        pipeline="p4",
        slice="175",
        status="completed",
        started_at=_STARTED,
        updated_at=_STARTED,
        rows=[
            ActionUsageRow("design", "dispatch", record, round=2),
            ActionUsageRow("tasks", "dispatch", None),
            ActionUsageRow("review", "review", None, unreadable=True),
        ],
        totals=usage_totals([record]),
        partial_loop=True,
    )

    document = run_report_json(report)

    assert json.loads(json.dumps(document)) == {
        "run_id": "run-1",
        "pipeline": "p4",
        "slice": "175",
        "status": "completed",
        "started_at": _STARTED.isoformat(),
        "updated_at": _STARTED.isoformat(),
        "rows": [
            {
                "step": "design",
                "round": 2,
                "action": "dispatch",
                "unreadable": False,
                "skipped": False,
                "usage": record.to_dict(),
            },
            {
                "step": "tasks",
                "round": None,
                "action": "dispatch",
                "unreadable": False,
                "skipped": False,
                "usage": None,
            },
            {
                "step": "review",
                "round": None,
                "action": "review",
                "unreadable": True,
                "skipped": False,
                "usage": None,
            },
        ],
        "totals": _TOTALS,
        "llm_actions": 3,
        "unrecorded": 2,
        "partial_loop": True,
    }


def test_reviews_report_names_the_file_and_not_its_path(tmp_path: Path) -> None:
    record = _record()
    path = tmp_path / "175-review.slice.usage.md"
    report = ReviewsUsageReport(
        reviews_dir=tmp_path,
        rows=[ReviewUsageRow(path, "20261014", "usage", "slice", None, "PASS", record)],
        totals=usage_totals([record]),
        excluded_run_ids=["run-abc"],
        skipped=1,
    )

    assert reviews_report_json(report) == {
        "reviews_dir": str(tmp_path),
        "missing_dir": False,
        "rows": [
            {
                "file": path.name,
                "date": "20261014",
                "slice": "usage",
                "review_type": "slice",
                "model": None,
                "verdict": "PASS",
                "usage": record.to_dict(),
            }
        ],
        "totals": _TOTALS,
        "excluded_run_ids": ["run-abc"],
        "skipped": 1,
    }
