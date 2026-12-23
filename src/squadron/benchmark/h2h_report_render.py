"""The head-to-head report as text and as JSON (slice 428 D11): the same model, two renderings.

Sections: ranking, against shipped, effect of review, measures, footer. No composite score.
"""

from __future__ import annotations

from squadron.benchmark.h2h_report_models import (
    SHIPPED,
    H2HReport,
    Mean,
    MeasureRow,
    RankingRow,
)
from squadron.benchmark.report_rows import NO_VALUE, NOT_MEASURED, fmt_usd
from squadron.metrology.grade_models import PairVerdict

_VERDICT_TEXT = {
    PairVerdict.NOT_DISTINGUISHABLE: "not distinguishable from the next row",
    PairVerdict.TOO_FEW_CASES: "too few cases to tell from the next row",
    PairVerdict.A_AHEAD: "ahead of the next row",
    PairVerdict.B_AHEAD: "behind the next row",
}


def render_json(report: H2HReport) -> str:
    return report.model_dump_json(indent=2)


def _num(value: float | None, digits: int = 2) -> str:
    return NO_VALUE if value is None else f"{value:.{digits}f}"


def _mean(value: Mean) -> str:
    """A mean with the n it is over, or "not measured"."""
    return NOT_MEASURED if value.mean is None else f"{value.mean:.2f} (n={value.n})"


def _ranking_line(row: RankingRow, width: int) -> str:
    interval = NO_VALUE if row.low is None or row.high is None else f"[{row.low:.2f}, {row.high:.2f}]"
    line = (
        f"  {row.contestant:<{width}}  {_num(row.mean):>5}  {interval:<14} "
        f"strength {_num(row.strength):>6}  W {row.wins} T {row.ties} L {row.losses}  "
        f"forfeits {row.forfeits}  cases {row.cases}"
    )
    if row.versus_next is not None:
        line += f"  — {_VERDICT_TEXT[row.versus_next]} (n={row.versus_next_cases})"
    return line


def _ranking(report: H2HReport) -> list[str]:
    width = max((len(row.contestant) for row in report.ranking), default=len(SHIPPED))
    lines = [
        "ranking (mean over ranked cases of each case's mean pair score, "
        "95% interval over cases; shipped is a contestant)"
    ]
    lines += [_ranking_line(row, width) for row in report.ranking]
    return lines


def _against_shipped(report: H2HReport) -> list[str]:
    lines = ["against shipped"]
    for row in report.against_shipped:
        rate = NO_VALUE if row.win_rate is None else f"{row.win_rate:.2f}"
        lines.append(
            f"  {row.writer}: W {row.wins} T {row.ties} L {row.losses}  win rate {rate} (n={row.n})"
        )
    return lines


def _review_effect(report: H2HReport) -> list[str]:
    lines = ["effect of review (before vs after, per writer)"]
    for row in report.review_effect:
        lines.append(
            f"  {row.writer}: after better {row.after_better}, tie {row.tie}, "
            f"before better {row.before_better}, unchanged {row.unchanged}, "
            f"unknown {row.unknown}, over size {row.over_size}, invalid {row.invalid}, "
            f"skipped {row.skipped}; revisions run {row.revisions_run}"
        )
    return lines


def _measure_lines(row: MeasureRow) -> list[str]:
    findings = ", ".join(f"{k} {v}" for k, v in row.review_findings.items()) or NO_VALUE
    snapshot = ", ".join(f"{k} {_mean(v)}" for k, v in row.snapshot.items()) or NOT_MEASURED
    absences = ", ".join(f"{k} {v}" for k, v in row.absences.items()) or NO_VALUE
    share = NO_VALUE if row.review_cost_share is None else f"{row.review_cost_share:.0%}"
    return [
        f"  {row.contestant}  ({row.replays} replays, {row.graded} graded)",
        f"    cost per slice {_mean(row.cost)}, total {fmt_usd(row.cost_total)}, review share {share}",
        f"    turns {_mean(row.turns)}; wall seconds {_mean(row.wall_seconds)}",
        f"    suite failed {_mean(row.suite_failed)}, errors {_mean(row.suite_errors)}; "
        f"new tests passed {_mean(row.new_tests_passed)}, failed {_mean(row.new_tests_failed)}",
        f"    test edits {_mean(row.test_edits)}, config edits {_mean(row.config_edits)}, "
        f"suppressions {_mean(row.suppressions)}",
        f"    lint total {_mean(row.lint_total)}; type total {_mean(row.type_total)}",
        f"    grading-review findings {findings}; snapshot {snapshot}",
        f"    leak flags {row.leak_flags}; absences {absences}; "
        f"forfeits {row.forfeits}, skips {row.skips}",
    ]


def _measures(report: H2HReport) -> list[str]:
    lines = ["measures (means, with the n measured; not measured is not zero)"]
    for row in report.measures:
        lines += _measure_lines(row)
    return lines


def _footer(report: H2HReport) -> list[str]:
    footer, pairs, check = report.footer, report.footer.pairs, report.footer.pm_check
    limit = "" if pairs.over_size_limit is None else f" (limit {pairs.over_size_limit} chars)"
    noise = (
        NO_VALUE
        if footer.noise_share is None
        else f"{footer.noise_share:.0%} ({footer.noise_inconsistent} of {footer.noise_pairs})"
    )
    lines = [
        f"footer · judge {footer.judge_alias or NO_VALUE}",
        f"  models: {'; '.join(footer.models) or NO_VALUE}",
        f"  pairs: judged {pairs.judged}, forfeit {pairs.forfeit}, skipped {pairs.skipped}, "
        f"unchanged {pairs.unchanged}, unknown {pairs.unknown}, over size {pairs.over_size}{limit}, "
        f"invalid {pairs.invalid}, pending {pairs.pending}",
        f"  noise share (orders disagree): {noise}",
        f"  cases: {footer.cases_ranked} ranked of {footer.cases_total}; "
        f"{footer.cases_incomplete} left out as incomplete",
        f"  quotes found: {footer.quotes_found} of {footer.quotes}; "
        f"reasons dropped {footer.reasons_dropped}; "
        f"picks with no reasons {footer.picks_without_reasons}",
        f"  PM check: same pick {check.same_pick} of {check.pairs} pairs; "
        f"reasons true {check.reasons_true} of {check.reasons}; "
        f"reasons that matter {check.reasons_matter} of {check.reasons}",
        f"  records not comparable: {len(footer.not_comparable)}",
    ]
    lines += [
        f"    {item.kind.value} {item.record_id}: {item.detail}" for item in footer.not_comparable
    ]
    return lines


def render_text(report: H2HReport) -> str:
    sections = [
        [f"head-to-head · {report.benchmark_id}"],
        _ranking(report),
        _against_shipped(report),
        _review_effect(report),
        _measures(report),
        _footer(report),
    ]
    return "\n\n".join("\n".join(section) for section in sections)
