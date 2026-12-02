"""Text and JSON forms of the public report (slice 429 D9)."""

from __future__ import annotations

from squadron.benchmark.pair_row import verdict_text
from squadron.benchmark.report_public_models import PublicPair, PublicReport, PublicRow
from squadron.benchmark.report_rows import NO_VALUE, fmt_counts, fmt_fraction, fmt_signed, fmt_usd
from squadron.metrology.grade_models import PairVerdict

NO_RESOLVED_CASE = "no resolved case"


def render_public_json(report: PublicReport) -> str:
    return report.model_dump_json(indent=2)


def render_public_text(report: PublicReport) -> str:
    counts = report.counts
    lines = [
        report.training_data_notice,
        "",
        f"benchmark {report.benchmark_id}  harness {report.harness_version}  "
        f"dataset {report.dataset_revision}",
        f"cases: {counts.compared} compared of {counts.planned} planned; "
        f"{counts.dropped} dropped (harness absence), {counts.incomplete} incomplete",
        "",
        *_resolved_section(report),
        "",
        *_pair_section(report),
        "",
        *_cost_section(report),
    ]
    return "\n".join(lines)


def _width(rows: tuple[PublicRow, ...]) -> int:
    return max((len(row.label) for row in rows), default=0)


def _resolved_section(report: PublicReport) -> list[str]:
    width = _width(report.rows)
    lines = ["Resolved"]
    for row in report.rows:
        tests = f"set test files edited: {row.test_files_edited} (replays: {row.replays_editing_tests})"
        lines.append(
            f"  {row.label:<{width}}  resolved {fmt_fraction(row.resolved_fraction)}  "
            f"n={row.cases}  k={row.samples}  "
            f"config absences: {fmt_counts(row.config_absences)}  {tests}"
        )
    return lines


def _pair_line(pair: PublicPair) -> str:
    comparison = pair.comparison
    if comparison.verdict is PairVerdict.TOO_FEW_CASES:
        judged = f"too few cases ({comparison.n_cases})"
    else:
        judged = (
            f"{fmt_signed(comparison.mean_difference)} "
            f"[{comparison.low:+.2f}, {comparison.high:+.2f}]  {verdict_text(comparison)}"
        )
    difference = pair.mean_cost_difference_usd
    cost = (
        NO_VALUE if difference is None else f"{'+' if difference >= 0 else '-'}${abs(difference):.2f}"
    )
    return f"  {comparison.label_a} vs {comparison.label_b}: {judged}  cost difference {cost}"


def _pair_section(report: PublicReport) -> list[str]:
    lines = ["Paired comparison (resolved fraction, a - b; cost per case, a - b)"]
    lines.extend(_pair_line(pair) for pair in report.pairs)
    if not report.pairs:
        lines.append(f"  {NO_VALUE}")
    return lines


def _cost_section(report: PublicReport) -> list[str]:
    width = _width(report.rows)
    lines = ["Cost"]
    for row in report.rows:
        per_resolved = (
            NO_RESOLVED_CASE if row.resolved_replays == 0 else fmt_usd(row.cost_per_resolved_usd)
        )
        review = "" if row.review_share is None else f"  review share {row.review_share:.0%}"
        unpriced = f"  {row.unpriced_replays} unpriced" if row.unpriced_replays else ""
        lines.append(
            f"  {row.label:<{width}}  mean {fmt_usd(row.mean_cost_usd)}  "
            f"total {fmt_usd(row.total_cost_usd)}  per resolved case {per_resolved}"
            f"{review}{unpriced}"
        )
    return lines
