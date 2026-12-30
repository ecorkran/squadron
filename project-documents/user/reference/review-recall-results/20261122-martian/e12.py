"""The verified recipe on the ten original cases, with and without its disputed findings: e12.py

Reads ten-cases.json, the three runs' reviews and Recipe sections, and ten-cases-labels.json: one label for every
CONCERN and FAIL finding and every disputed one (a bug id of the case, adjacent, real, style or wrong, by the
runbook's "Scoring" rules). "with disputed" is what the reviewers raised; "without" is what still gates.
Written for slice 953 (D8).
"""
import collections, json, pathlib, re, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from recipe_sections import disputed_rows, print_verify_totals
LABEL, RUNS = "haiku-line-pass-verified", (1, 2, 3)
OTHER_LABELS = ("adjacent", "real", "style", "wrong")
CORRECT_OTHERS = ("adjacent", "real")  # count toward precision beside the hits

cases = json.load(open(HERE / "ten-cases.json"))
case_dir = HERE.parents[1] / "review-recall-cases"
bugs = {name: re.findall(r"^- id: (\S+)", (case_dir / f"{name}.yaml").read_text(), re.M) for name in cases}
output = lambda name, run, suffix: HERE / "out" / f"{name}-{LABEL}-{run}{suffix}"

sections, findings, reasons = [], collections.Counter(), {}
for name in cases:
    for run in RUNS:
        sections.append(output(name, run, ".md").read_text())
        for f in json.loads(output(name, run, ".json").read_text())["findings"]:
            if str(f.get("severity", "")).upper() in ("CONCERN", "FAIL"):
                findings[(name, run, " ".join(f["title"].split()), False)] += 1
        for row in disputed_rows(sections[-1]):
            findings[(name, run, row["Title"], True)] += 1
            reasons[(name, run, row["Title"])] = row["Disputed by"]

labels = json.load(open(HERE / "ten-cases-labels.json"))
key = lambda entry: (entry["case"], entry["run"], " ".join(entry["title"].split()), entry["disputed"])
labelled = collections.Counter(map(key, labels))
bad = [e for e in labels if e["label"] not in (*bugs[e["case"]], *OTHER_LABELS) or not e["reason"].strip()]
missing, extra = findings - labelled, labelled - findings
if bad or missing or extra:
    sys.exit("\n".join([*(f"bad label: {e}" for e in bad), *(f"unlabelled: {k}" for k in missing), *(f"no such finding: {k}" for k in extra)]))
print(f"{len(labels)} findings, every one labelled once\n")

total_bugs = sum(map(len, bugs.values()))
hit_runs = lambda entries: {(e["case"], e["label"], e["run"]) for e in entries if e["label"] in bugs[e["case"]]}
views = {"with disputed": labels, "without disputed": [e for e in labels if not e["disputed"]]}
print(f"{'':18}{'recall by run':>22}{'recall':>9}{'bugs ever hit':>15}{'precision':>11}{'findings':>10}{'adjacent':>10}{'real':>6}{'style':>7}{'wrong':>7}")
for view, entries in views.items():
    hits = hit_runs(entries)
    per_run = " ".join(f"{sum(r == run for _, _, r in hits)}/{total_bugs}" for run in RUNS)
    count = collections.Counter(e["label"] if e["label"] in OTHER_LABELS else "hit" for e in entries)
    correct = count["hit"] + sum(count[x] for x in CORRECT_OTHERS)
    ever = len({(c, b) for c, b, _ in hits})
    print(f"{view:18}{per_run:>22}{len(hits) / (total_bugs * len(RUNS)):>9.1%}{f'{ever}/{total_bugs}':>15}{correct / len(entries):>11.1%}{len(entries):>10}{count['adjacent']:>10}{count['real']:>6}{count['style']:>7}{count['wrong']:>7}")

print("\nruns (of 3) that hit each known bug, with disputed -> without:")
for name, ids in bugs.items():
    for bug in ids:
        with_, without = (sum((name, bug, run) in hit_runs(e) for run in RUNS) for e in views.values())
        print(f"  {name} {bug}: {with_} -> {without}")

print()
print_verify_totals(sections)

disputed = [e for e in labels if e["disputed"]]
print(f"\ndisputed findings ({len(disputed)}), by label: {dict(collections.Counter(e['label'] for e in disputed))}")
for e in disputed:
    print(f"\n  {e['case']} run {e['run']} [{e['label']}] {e['title']}\n  label: {e['reason']}\n  disputed by: {reasons[(e['case'], e['run'], ' '.join(e['title'].split()))]}")
