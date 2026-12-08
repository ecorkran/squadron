"""The production dedupe against the measured check of 2026-11-29 (slice 435, D5, D8).

No model call: the reading set's findings and the check's stored replies are read in place,
and the check's script is loaded by path so its prompt, parse and count are the reference.
"""

from __future__ import annotations

import importlib.util
import json
import shutil
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

from squadron.metrology.recall_run_models import RecallFinding, content_key
from squadron.recipes.dedupe import (
    DedupeRun,
    LabeledFinding,
    RunKey,
    label_findings,
    merge_group,
    parse_groups,
    render_labeled_findings,
    representative,
    run_key,
)
from squadron.review.models import ReviewFinding, Severity
from squadron.review.parsers import verdict_from_findings
from squadron.review.review_client import assemble_system_prompt
from squadron.review.templates import load_template

REPO_ROOT = Path(__file__).resolve().parents[2]
RESULTS = REPO_ROOT / "project-documents/user/reference/review-recall-results"
READING = RESULTS / "20261122-reading"
CHECK = RESULTS / "20261129-dedupe"
REPLIES = CHECK / "replies"
DEDUPE_TEMPLATE = REPO_ROOT / "src/squadron/data/templates/dedupe.yaml"
SAMPLE_CASES = (
    "context-forge-210-slice",
    "context-forge-240-arch",
    "migratory-149-slice",
    "squadron-362-design",
)
REPLY_SUFFIX = ".reply.txt"
REVIEWER = "haiku-xhigh"


def _script() -> ModuleType:
    spec = importlib.util.spec_from_file_location("dedupe_spike", CHECK / "dedupe_spike.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


SCRIPT = _script()


def _slots() -> dict[str, dict[int, str]]:
    """As the script's ``main`` builds them: haiku-xhigh, arm ``new``, keyed by run."""
    slots: dict[str, dict[int, str]] = {}
    for key, entry in json.loads((READING / "map.json").read_text(encoding="utf-8")).items():
        if entry["alias"] == "haiku-xhigh" and entry["arm"] == "new":
            case_name, slot = key.split("/")
            slots.setdefault(case_name, {})[entry["run"]] = slot
    return slots


SLOTS = _slots()


def _case(name: str) -> dict[str, Any]:
    case = SCRIPT.load_case(READING / "grade" / name, SLOTS[name])
    assert case is not None, f"{name}: the check wrote a reply, so the case has gating findings"
    return case


def _recall(finding_id: str, raw: dict[str, Any]) -> RecallFinding:
    location = raw.get("location")
    return RecallFinding(
        finding_id=finding_id,
        content_key=content_key(location, raw["title"], raw["description"]),
        severity=raw["severity"],
        category=None,
        location=location,
        title=raw["title"],
        description=raw["description"],
    )


def _labeled(case: dict[str, Any]) -> tuple[LabeledFinding, ...]:
    """The case's ``A`` labels as run 1 and ``B`` labels as run 2, in label order."""
    runs: dict[str, list[RecallFinding]] = {"A": [], "B": []}
    for label, raw in case["findings"].items():
        run = runs[label[0]]
        run.append(_recall(f"F{len(run) + 1}", raw))
    labeled = label_findings(DedupeRun(REVIEWER, 1, runs["A"]), DedupeRun(REVIEWER, 2, runs["B"]))
    assert [item.label for item in labeled] == list(case["findings"])
    return labeled


def _script_groups(case: dict[str, Any], tmp_path: Path) -> list[list[str]]:
    reply = tmp_path / f"{case['case']}{REPLY_SUFFIX}"
    shutil.copy(REPLIES / reply.name, reply)
    assert reply.exists()  # so ``ask`` never reaches its subprocess
    return SCRIPT.ask(case, tmp_path, "unused", "unused")


@pytest.mark.parametrize("name", SAMPLE_CASES)
def test_prompt_groups_and_count_match_the_check(name: str, tmp_path: Path) -> None:
    case = _case(name)
    labeled = _labeled(case)
    template = load_template(DEDUPE_TEMPLATE)

    assert template.build_prompt({"findings": render_labeled_findings(labeled)}) == SCRIPT.prompt_for(
        case
    )

    script_groups = _script_groups(case, tmp_path)
    reply = (REPLIES / f"{name}{REPLY_SUFFIX}").read_text(encoding="utf-8")
    groups = parse_groups(reply, {item.label: item.member for item in labeled})
    assert [list(group) for group in groups] == script_groups

    after = len(labeled) - sum(len(group) - 1 for group in groups)
    assert after == SCRIPT.score(case, script_groups)["after"]


def test_system_prompt_is_the_script_system_text() -> None:
    template = load_template(DEDUPE_TEMPLATE)
    assert assemble_system_prompt(template, None, no_tools=True) == SCRIPT.SYSTEM


def _review_finding(raw: dict[str, Any]) -> ReviewFinding:
    return ReviewFinding(
        severity=Severity(raw["severity"]),
        title=raw["title"],
        description=raw["description"],
        location=raw.get("location"),
    )


REPLY_CASES = sorted(path.name.removesuffix(REPLY_SUFFIX) for path in REPLIES.glob(f"*{REPLY_SUFFIX}"))


def test_every_stored_reply_is_checked() -> None:
    assert len(REPLY_CASES) == 43


@pytest.mark.parametrize("name", REPLY_CASES)
def test_dedupe_never_changes_the_verdict(name: str) -> None:
    """D8: the merged findings give the verdict the unmerged findings give."""
    case = _case(name)
    labeled = _labeled(case)
    by_label = {item.label: item for item in labeled}
    sources: dict[RunKey, dict[str, ReviewFinding]] = {(REVIEWER, 1): {}, (REVIEWER, 2): {}}
    for item in labeled:
        sources[run_key(item.member)][item.member.finding_id] = _review_finding(
            case["findings"][item.label]
        )
    reply = (REPLIES / f"{name}{REPLY_SUFFIX}").read_text(encoding="utf-8")
    groups = parse_groups(reply, {label: item.member for label, item in by_label.items()})

    grouped = {label for group in groups for label in group}
    merged: list[ReviewFinding] = []
    for group in groups:
        members = [by_label[label].member for label in group]
        shown = representative(members, sources)
        merged.append(merge_group(members, sources, sources[run_key(shown)][shown.finding_id]))
    merged += [
        sources[run_key(item.member)][item.member.finding_id]
        for item in labeled
        if item.label not in grouped
    ]
    unmerged = [finding for run in sources.values() for finding in run.values()]
    assert verdict_from_findings(merged) == verdict_from_findings(unmerged)
