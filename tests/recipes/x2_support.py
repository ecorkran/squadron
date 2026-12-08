"""A scripted ``haiku-xhigh-x2`` slice review, shared by the CLI and pipeline parity tests
(slice 435, Task 16): both run the same answers and must write the same review structure."""

from __future__ import annotations

from pathlib import Path

from squadron.review.models import Severity, Verdict
from squadron.review.persistence import SliceInfo
from tests.recipes.support import Scripted, review_finding, review_result

X2 = "haiku-xhigh-x2"
DESIGN = "project-documents/user/slices/100-slice.fixture.md"
ARCH = "project-documents/user/architecture/100-arch.fixture.md"
SLICE_INFO = SliceInfo(
    index=100,
    name="fixture",
    slice_name="fixture",
    design_file=DESIGN,
    task_files=[],
    arch_file=ARCH,
    project="fixture",
)
RUN1 = [review_finding("shared-concern"), review_finding("only-one")]
RUN2 = [review_finding("shared-fail", Severity.FAIL), review_finding("only-two")]
#: The stage labels and the findings, in order, both entry points must write.
STAGE_LABELS = ["review haiku-xhigh, 1 of 2", "review haiku-xhigh, 2 of 2", "dedupe haiku"]
FINDING_TITLES = ["shared-fail", "only-one", "only-two"]
RECIPE_ROWS = [
    "| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | vendor/x | ok | 2 findings | $0.0100 |",
    "| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | vendor/x | ok | 2 findings | $0.0100 |",
    "| dedupe haiku | dedupe | haiku | vendor/x | ok | 4 → 3 findings | $0.0010 |",
]


def x2_script() -> dict[str, list[Scripted]]:
    return {
        "haiku-xhigh": [review_result(RUN1), review_result(RUN2, Verdict.FAIL)],
        "haiku": [review_result([], Verdict.PASS, raw='{"groups": [["A1", "B1"]]}', cost=0.001)],
    }


def write_documents(repo: Path) -> None:
    for name in (DESIGN, ARCH):
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        (repo / name).write_text("# document\n", encoding="utf-8")


def recipe_rows(text: str) -> list[str]:
    """The ``## Recipe`` table's stage rows."""
    return [line for line in text.splitlines() if line.startswith(("| review ", "| dedupe "))]


def finding_titles(text: str) -> list[str]:
    findings = text.split("## Findings", 1)[1]
    return [line.split("] ", 1)[1] for line in findings.splitlines() if line.startswith("### [")]
