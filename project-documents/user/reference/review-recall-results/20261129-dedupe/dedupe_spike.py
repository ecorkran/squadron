"""Spike for slice 435: can a cheap model group duplicate findings across two repeats?

Reads the 2026-11-22 reading set (haiku-xhigh, current templates, runs 1 and 2 on 43
documents), asks a model to group findings that report the same defect, and scores the
groups against the flaw labels in each case's hits.json. Writes nothing to the repo.

Usage: dedupe_spike.py <reading-dir> <out-dir> <model-id> <profile> [case-limit] [--capped]

Each finding's whole description is sent. --capped cuts it to 700 characters (the first
run of 2026-11-29). A reply already in <out-dir> is reused, so use a new directory to ask again.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from pathlib import Path

GATING = {"CONCERN", "FAIL"}
DESCRIPTION_CHARS = 700
SYSTEM = (
    "You compare review findings. You have everything you need in the prompt. "
    "Do not use tools. Answer with one JSON object and nothing else."
)
INSTRUCTIONS = """Two reviewers read the same document and each wrote findings. Findings \
from the first reviewer are numbered A1, A2, ...; from the second, B1, B2, ....

Group the findings that report the same defect. Two findings are the same defect only \
when one fix to the document would settle both. Findings about the same section, the same \
file or the same topic are NOT the same defect unless the fix is the same. When unsure, \
leave them apart.

Answer with JSON only, in this shape, listing only groups of two or more:
{"groups": [["A1", "B3"], ["A4", "A6", "B2"]]}
If nothing matches, answer {"groups": []}.

Findings:
"""


def load_case(case_dir: Path, slots: dict[int, str]) -> dict[str, object] | None:
    """The gating findings of both runs, labelled, and each one's flaw ids."""
    hits = json.loads((case_dir / "hits.json").read_text())
    labelled: dict[str, dict[str, object]] = {}
    flaws_of: dict[str, set[str]] = {}
    for run, prefix in ((1, "A"), (2, "B")):
        slot = slots[run]
        review = json.loads((case_dir / f"{slot}.json").read_text())
        number = 0
        for finding in review["findings"]:
            if finding["severity"] not in GATING:
                continue
            number += 1
            label = f"{prefix}{number}"
            labelled[label] = finding
            flaws_of[label] = {
                flaw["id"] for flaw in hits["flaws"] if finding["i"] in flaw["hits"].get(slot, [])
            }
    if not labelled:
        return None
    return {"case": case_dir.name, "findings": labelled, "flaws_of": flaws_of}


def prompt_for(case: dict[str, object]) -> str:
    lines = [INSTRUCTIONS]
    for label, finding in case["findings"].items():  # type: ignore[union-attr]
        description = " ".join(str(finding["description"]).split())
        if "--capped" in sys.argv:
            description = description[:DESCRIPTION_CHARS]
        lines.append(
            f"{label} [{finding['severity']}] {finding['title']}\n"
            f"  location: {finding.get('location')}\n  {description}\n"
        )
    return "\n".join(lines)


def ask(case: dict[str, object], out_dir: Path, model: str, profile: str) -> list[list[str]]:
    name = str(case["case"])
    prompt_file = out_dir / f"{name}.prompt.txt"
    reply_file = out_dir / f"{name}.reply.txt"
    if not reply_file.exists():
        prompt_file.write_text(prompt_for(case))
        done = subprocess.run(
            [
                "sq",
                "_dispatch-run",
                "--prompt-file",
                str(prompt_file),
                "--model",
                model,
                "--profile",
                profile,
                "--system-prompt",
                SYSTEM,
            ],
            capture_output=True,
            text=True,
            timeout=600,
            check=False,
        )
        if done.returncode != 0:
            raise RuntimeError(f"{name}: sq exited {done.returncode}: {done.stderr[-400:]}")
        reply_file.write_text(done.stdout)
    reply = reply_file.read_text()
    found = re.search(r"\{.*\}", reply, re.DOTALL)
    if found is None:
        raise RuntimeError(f"{name}: no JSON object in the reply: {reply[:300]}")
    return [list(group) for group in json.loads(found.group(0))["groups"]]


def score(case: dict[str, object], groups: list[list[str]]) -> dict[str, int]:
    flaws_of: dict[str, set[str]] = case["flaws_of"]  # type: ignore[assignment]
    group_of = {label: index for index, group in enumerate(groups) for label in group}
    unknown = [label for label in group_of if label not in flaws_of]
    if unknown:
        raise RuntimeError(f"{case['case']}: groups name unknown findings {unknown}")
    a_labels = [label for label in flaws_of if label.startswith("A")]
    b_labels = [label for label in flaws_of if label.startswith("B")]
    counts = {"same": 0, "same_merged": 0, "different": 0, "different_merged": 0}
    for a, b in product(a_labels, b_labels):
        if not flaws_of[a] or not flaws_of[b]:
            continue  # an unlabelled finding: nothing says whether the pair is a duplicate
        merged = a in group_of and group_of.get(a) == group_of.get(b)
        kind = "same" if flaws_of[a] & flaws_of[b] else "different"
        counts[kind] += 1
        counts[f"{kind}_merged"] += int(merged)
    counts["findings"] = len(flaws_of)
    counts["after"] = len(flaws_of) - sum(len(group) - 1 for group in groups)
    counts["run1"] = len(a_labels)
    return counts


def main() -> None:
    args = [arg for arg in sys.argv[1:] if not arg.startswith("--")]
    reading, out_dir, model, profile = Path(args[0]), Path(args[1]), args[2], args[3]
    limit = int(args[4]) if len(args) > 4 else None
    out_dir.mkdir(parents=True, exist_ok=True)
    slot_map = json.loads((reading / "map.json").read_text())
    slots: dict[str, dict[int, str]] = {}
    for key, entry in slot_map.items():
        if entry["alias"] == "haiku-xhigh" and entry["arm"] == "new":
            case_name, slot = key.split("/")
            slots.setdefault(case_name, {})[entry["run"]] = slot
    cases = []
    for case_name in sorted(slots)[:limit]:
        loaded = load_case(reading / "grade" / case_name, slots[case_name])
        if loaded is not None:
            cases.append(loaded)
    with ThreadPoolExecutor(max_workers=4) as pool:
        grouped = list(pool.map(lambda case: ask(case, out_dir, model, profile), cases))
    totals: dict[str, int] = {}
    for case, groups in zip(cases, grouped, strict=True):
        for key, value in score(case, groups).items():
            totals[key] = totals.get(key, 0) + value
    totals["cases"] = len(cases)
    print(json.dumps(totals, indent=2))
    same, different = totals["same"], totals["different"]
    print(f"true duplicates merged: {totals['same_merged']}/{same}")
    print(f"different flaws merged: {totals['different_merged']}/{different}")
    print(
        f"findings per document: one run {totals['run1'] / len(cases):.1f}, "
        f"two runs {totals['findings'] / len(cases):.1f}, "
        f"after dedupe {totals['after'] / len(cases):.1f}"
    )


if __name__ == "__main__":
    main()
