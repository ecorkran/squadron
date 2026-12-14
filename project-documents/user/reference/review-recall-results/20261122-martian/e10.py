"""What two truth-only verifiers dispute, by severity: e10.py HARNESS_MODEL_DIR

e6.py's inputs (haiku-xhigh's behavior-lane findings, the comb/truth-<model> kept lists, the judge's verdicts on
sq-haiku-lane-t), counted per finding instead of per judged issue, for all findings, CONCERN only and FAIL only.
A finding is real when the judge matched it to a golden comment of any type, false when it only holds false positives,
and untraced when no judged issue traces to it. Written 2026-12-14 for slice 953's design.
"""
import collections, difflib, json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
LANE = {"correctness", "security-hygiene", "error-handling-observability", "consistency-rot", "type-contract-debt"}
VERIFIERS = ["sol-r", "opus-high"]
ev = json.load(open(pathlib.Path(sys.argv[1]) / "evaluations.json")); cases = json.load(open(HERE / "cases.json"))
for severities in (("CONCERN", "FAIL"), ("CONCERN",), ("FAIL",)):
    rows = collections.defaultdict(collections.Counter)
    for url, case in cases.items():
        r = ev[url]["sq-haiku-lane-t"]; fs = json.load(open(HERE / "out" / f"{case['name']}-haiku-xhigh-1.json"))["findings"]
        pool = [i for i, f in enumerate(fs) if str(f.get("severity", "")).upper() in ("CONCERN", "FAIL") and str(f.get("category")) in LANE]
        kept = {v: set(json.load(open(HERE / "comb" / f"truth-{v}" / f"{case['name']}-haiku-xhigh-1.json"))["kept"]) for v in VERIFIERS}
        trace = lambda text: max(pool, key=lambda i: difflib.SequenceMatcher(None, text.lower(), fs[i]["title"].lower()).ratio())
        label = collections.defaultdict(set)
        for tp in r["true_positives"]: label[trace(tp["matched_candidate"])].add("real")
        for fp in r["false_positives"]: label[trace(fp["candidate"])].add("false")
        for i in pool:
            if str(fs[i]["severity"]).upper() not in severities: continue
            kind = "real" if "real" in label[i] else "false" if "false" in label[i] else "untraced"
            names = ["sent"] + [f"disputed by {v}" for v in VERIFIERS if i not in kept[v]]
            if all(i not in kept[v] for v in VERIFIERS): names.append("disputed by both")
            for name in names: rows[name]["n"] += 1; rows[name][kind] += 1
    print(" + ".join(severities))
    for name in ["sent"] + [f"disputed by {v}" for v in VERIFIERS] + ["disputed by both"]:
        c = rows[name]
        print(f"  {name:22}{c['n']:>5} findings  real {c['real']:>3}  false {c['false']:>3}  untraced {c['untraced']:>2}  share real {c['real'] / max(1, c['n']):.0%}")
