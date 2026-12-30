"""Where the known bugs land when Sonnet 5.6's findings are triaged: e18.py TRIAGE_DIR (one folder a set, from triage_set.py).

A finding is matched to bugs by the stored whole-finding judge (RESULTS.md section 25), not by its title as in e17.py. A bug
counts once, in the best pile any of its findings reached. The triage gets CONCERN and FAIL findings inside the change only.
"""
import json, pathlib, sys

T, HERE = pathlib.Path(sys.argv[1]), pathlib.Path(__file__).resolve().parent
G = pathlib.Path.home() / ".config/squadron/gauntlet-20261223"; X = G / "crossjudge/all"
PILES = ("BLOCK", "FIX", "SKIP", "DROP", "UNDECIDED")
SEVERE = ("critical", "high")
severity123 = {p["url"]: [b["severity"].lower() for b in p["bugs"]] for p in json.loads((G / "repo/bench/final-test/results.json").read_text())["pull_requests"]}
golden = {}
for url, entries in json.loads((HERE / "harness-results/claude-sonnet-5-5/evaluations.json").read_text()).items():
    for e in entries.values():
        for row in (e.get("true_positives") or []) + (e.get("false_negatives") or []):
            golden[(url, " ".join(row["golden_comment"].split()))] = str(row["severity"]).lower()
bugs50 = json.loads((G / "crossjudge/bugs.json").read_text())
severity50 = {u: [golden.get((u, " ".join(b.split())), "?") for b in bs] for u, bs in bugs50.items()}
SETS = {
    "sonnet56-123": (G / "work/cases.json", str(G / "work/sonnet-high-1/{name}.json"), G / "batch123/sonnet-high-1.jsonl", severity123),
    "sonnet56-50-1": (HERE / "cases.json", str(HERE / "out/{name}-sonnet56-high-1.json"), X / "judged-sonnet56-high-1.jsonl", severity50),
    "sonnet56-50-2": (HERE / "cases.json", str(HERE / "out/{name}-sonnet56-high-2.json"), X / "judged-sonnet56-high-2.jsonl", severity50),
}
for name, (cases, pattern, judged, severity) in SETS.items():
    cases = json.loads(cases.read_text())
    found = {r["url"]: (r["found"], r["comments"]) for r in map(json.loads, open(judged))}
    sent, matching = dict.fromkeys(PILES, 0), dict.fromkeys(PILES, 0)
    best, cost, done, blocked = {}, 0.0, 0, 0
    for url, case in cases.items():
        path = T / name / f"{case['name']}.json"
        if not path.exists():
            continue
        done += 1
        out, review = json.loads(path.read_text()), json.loads(pathlib.Path(pattern.format(name=case["name"])).read_text())
        cost += out["cost_usd"] or 0
        pile = {i: out["decisions"].get(str(i), ["UNDECIDED"])[0] for i in out["sent"]}
        blocked += "BLOCK" in pile.values()
        for p in pile.values():
            sent[p] += 1
        # The judge numbered CONCERN and FAIL findings in order, those outside the change last.
        order = [i for i, f in enumerate(review["findings"]) if str(f["severity"]).upper() in ("CONCERN", "FAIL")]
        hits, comments = found.get(url, ({}, None))
        outside = sum(str(f["severity"]).upper() in ("CONCERN", "FAIL") for f in review.get("outside_change") or [])
        assert comments in (None, len(order) + outside), (case["name"], comments, len(order), outside)
        real = set()
        for bug, numbers in hits.items():
            for i in (order[n] for n in numbers if n < len(order)):
                if i in pile:
                    real.add(i)
                    key = (url, int(bug))
                    best[key] = min(best.get(key, "UNDECIDED"), pile[i], key=PILES.index)
        for i in real:
            matching[pile[i]] += 1
    print(f"\n{name}: {done} of {len(cases)} reviews, {sum(sent.values())} findings, {sum(len(severity[u]) for u in cases)} bugs, {blocked} PRs with a BLOCK, ${cost:.2f}")
    for p in PILES:
        if sent[p]:
            mine = [k for k, v in best.items() if v == p]
            print(f"  {p:9} {sent[p]:4} findings, {sent[p]/done:.1f} a PR, {matching[p]:3} match ({100*matching[p]/sent[p]:.0f}%), {len(mine):3} bugs, {sum(severity[u][b] in SEVERE for u, b in mine):3} critical or high")
