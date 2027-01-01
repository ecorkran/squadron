"""The usage reports as JSON-ready data, for ``sq stats --json`` and the MCP server.

The tables in ``cli/stats_views.py`` show the same values. No aggregation happens here:
totals come from the report.
"""

from __future__ import annotations

from squadron.stats.reviews_report import ReviewsUsageReport
from squadron.stats.usage_report import RunUsageReport, UsageTotals


def run_report_json(report: RunUsageReport) -> dict[str, object]:
    """The run report as JSON-ready data: the same rows and totals the table shows."""
    return {
        "run_id": report.run_id,
        "pipeline": report.pipeline,
        "slice": report.slice,
        "status": report.status,
        "started_at": report.started_at.isoformat(),
        "updated_at": report.updated_at.isoformat(),
        "rows": [
            {
                "step": row.step,
                "round": row.round,
                "action": row.action_type,
                "unreadable": row.unreadable,
                "skipped": row.skipped,
                "usage": None if row.record is None else row.record.to_dict(),
            }
            for row in report.rows
        ],
        "totals": _totals_json(report.totals),
        "llm_actions": report.llm_actions,
        "unrecorded": report.unrecorded,
        "partial_loop": report.partial_loop,
    }


def reviews_report_json(report: ReviewsUsageReport) -> dict[str, object]:
    """The reviews report as JSON-ready data."""
    return {
        "reviews_dir": str(report.reviews_dir),
        "missing_dir": report.missing_dir,
        "rows": [
            {
                "file": row.path.name,
                "date": row.date,
                "slice": row.slice,
                "review_type": row.review_type,
                "model": row.model,
                "verdict": row.verdict,
                "usage": row.record.to_dict(),
            }
            for row in report.rows
        ],
        "totals": _totals_json(report.totals),
        "excluded_run_ids": report.excluded_run_ids,
        "skipped": report.skipped,
    }


def _totals_json(totals: UsageTotals) -> dict[str, object]:
    usage = totals.usage
    return {
        "turns": totals.turns,
        "tokens": {
            "prompt": usage.prompt,
            "cached": usage.cached,
            "cache_write": usage.cache_write,
            "completion": usage.completion,
            "reasoning": usage.reasoning,
        },
        "cost_usd": totals.cost_usd,
        "priced": totals.priced,
    }
