"""How one instance's harness result becomes a grade's result or absence (slice 429 D8).

The table: resolved is a pass, a patch that applied but did not resolve is a fail, a patch
that did not apply is ``diff_apply_failed``, a timeout is ``grader_timeout``, and anything
infrastructural, ambiguous or missing is ``grader_infra_failure``. Every infrastructure
failure and every missing report is logged at WARNING here.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass

from squadron.benchmark.public_harness import (
    HarnessRun,
    InstanceReport,
    InstanceVerdict,
)
from squadron.benchmark.public_import import DETAIL_CHARS
from squadron.metrology.grade_models import GradeAbsence

_logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Verdict:
    """A graded report, or the absence that stands in for one."""

    #: Set exactly when the instance was graded: resolved or unresolved.
    report: InstanceReport | None
    absence: GradeAbsence | None
    detail: str | None


def _absent(absence: GradeAbsence, detail: str) -> Verdict:
    return Verdict(None, absence, detail)


def verdict_of(
    instance: str, report: InstanceReport | None, run: HarnessRun, overall_s: float
) -> Verdict:
    """The D8 table applied to one instance's report (``None`` when it left none)."""
    if report is None:
        return _unreported(instance, run, overall_s)
    match report.verdict:
        case InstanceVerdict.RESOLVED | InstanceVerdict.UNRESOLVED:
            return Verdict(report, None, None)
        case InstanceVerdict.NOT_APPLIED:
            return _absent(GradeAbsence.DIFF_APPLY_FAILED, report.detail)
        case InstanceVerdict.TIMED_OUT:
            return _absent(GradeAbsence.GRADER_TIMEOUT, report.detail)
        case InstanceVerdict.NO_TEST_RESULT:
            _logger.warning("harness found no test result for %s: %s", instance, report.detail)
            return _absent(GradeAbsence.GRADER_INFRA_FAILURE, report.detail)


def _unreported(instance: str, run: HarnessRun, overall_s: float) -> Verdict:
    if run.timed_out:
        detail = f"the harness was killed after {overall_s:g}s and left no report"
        _logger.warning("instance %s: %s", instance, detail)
        return _absent(GradeAbsence.GRADER_TIMEOUT, detail)
    tail = run.stderr_tail[-DETAIL_CHARS:]
    detail = f"the harness left no report (exit {run.returncode}): {tail}"
    _logger.warning("instance %s: %s", instance, detail)
    return _absent(GradeAbsence.GRADER_INFRA_FAILURE, detail)


def image_problem(
    instance: str, image_reference: str, recorded: str | None, local: str | None
) -> Verdict:
    """The infrastructure failure of a replay whose image is not the one it ran on."""
    if local is None:
        detail = f"image {image_reference} is not available locally to compare"
    elif recorded is None:
        detail = f"the replay records no image id to compare with local {local}"
    else:
        detail = f"image {image_reference} is {local} locally; the replay ran on {recorded}"
    _logger.warning("instance %s: %s", instance, detail)
    return _absent(GradeAbsence.GRADER_INFRA_FAILURE, detail)
