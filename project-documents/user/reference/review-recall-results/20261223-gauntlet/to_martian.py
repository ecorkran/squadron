"""Give built-in reviews the shape ../20261122-martian/convert.py reads: to_martian.py WORK_DIR BUILTIN_LABEL OUT_LABEL.

A finding's title is its summary without the severity label and the "Fix:" part, since every entry of that set is judged on titles.
"""
import json, pathlib, re, sys
WORK, label, name = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3]
out = pathlib.Path(__file__).resolve().parent.parent / "20261122-martian" / "out"
n = total = 0
for case in json.loads((WORK / "cases.json").read_text()).values():
    path = WORK / label / f"{case['name']}.json"
    if not path.exists():
        print("missing", case["name"]); continue
    review = json.loads(path.read_text()); findings = []
    for f in review["findings"]:
        title = re.sub(r"^\s*\[\w+\]\s*", "", f["summary"]).split("Fix:")[0].strip()
        findings.append({"severity": "CONCERN", "title": title, "description": f["failure_scenario"], "category": None, "location": f"{f['file']}:{f['line']}"})
    n += 1; total += len(findings)
    (out / f"{case['name']}-{name}-1.json").write_text(json.dumps({"findings": findings, "cost_usd": review["cost_usd"], "duration_seconds": review["duration_seconds"]}, indent=1))
print(name, n, "reviews", total, "findings")
