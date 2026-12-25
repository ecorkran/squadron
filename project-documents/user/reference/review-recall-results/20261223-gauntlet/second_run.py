"""claude-sonnet-5-6 (high), run 1 against run 2 on the 123 (RESULTS.md section 25): second_run.py prep | table

prep writes run 2's comments with its NOTE findings, for judge_batch.py. table reads the stored judge replies.
"""
import json, pathlib, random, statistics, sys
G = pathlib.Path.home() / ".config/squadron/gauntlet-20261223"; E, W, B = G / "equal", G / "work", G / "batch123"
bugs = json.loads((B / "bugs.json").read_text())
if sys.argv[1] == "prep":
    with (E / "ours123-2.jsonl").open("w") as f:
        for url, case in json.loads((W / "cases.json").read_text()).items():
            r = json.loads((W / "sonnet-high-2" / f"{case['name']}.json").read_text())
            for x in r["findings"] + (r.get("outside_change") or []):
                if str(x["severity"]).upper() in ("CONCERN", "FAIL", "NOTE"):
                    f.write(json.dumps({"pull_request": url, "text": f"{x['title']}\n\n{x['description']}"}) + "\n")
    sys.exit()
severity = {p["url"]: [b["severity"] for b in p["bugs"]] for p in json.loads((G / "repo/bench/final-test/results.json").read_text())["pull_requests"]}
assert all(len(severity[u]) == len(b) for u, b in bugs.items())
def show(name, judged, comments):
    rows = [json.loads(l) for l in open(judged)]; found = {u: set() for u in bugs}; matched = 0
    for r in rows:
        found[r["url"]] = {int(i) for i, v in r["found"].items() if v}; matched += len({n for v in r["found"].values() for n in v})
    c = [json.loads(l)["pull_request"] for l in open(comments)]; asked = {u for u in set(c) if bugs[u]}
    assert asked == {r["url"] for r in rows}, "not fully judged"
    high = sum(severity[u][i] == "high" for u in bugs for i in found[u])
    print(f"{name:26} {sum(map(len, found.values()))} bugs, {high} high, {matched}/{len(c)} = {100 * matched / len(c):.0f}% match, {len(c) / len(bugs):.1f} a PR"); return found
def gap(x, y):
    rnd, u, s = random.Random(625), list(bugs), []
    for _ in range(5000):
        d = rnd.choices(u, k=len(u)); s.append(100 * sum(len(x[k]) - len(y[k]) for k in d) / sum(len(bugs[k]) for k in d))
    s.sort(); return f"{100 * sum(len(x[k]) - len(y[k]) for k in u) / sum(map(len, bugs.values())):+.1f} ({s[125]:+.1f} to {s[-126]:+.1f})"
def both(a, b):
    size = lambda f: sum(len(f(a[u], b[u])) for u in bugs)
    print(f"  in both {size(set.__and__)}, only run 1 {size(set.__sub__)}, only run 2 {size(lambda x, y: y - x)}, either {size(set.__or__)}; run 2 minus run 1 {gap(b, a)}")
both(*(show(f"run {r}", B / f"sonnet-high-{r}.jsonl", W / f"sonnet-high-{r}-comments.jsonl") for r in (1, 2)))
notes = [show(f"run {r}, with notes", E / f"judged-ours123{s}.jsonl", E / f"ours123{s}.jsonl") for r, s in ((1, ""), (2, "-2"))]; both(*notes)
limit = show("built-in, limit 10", B / "builtin-claude-sonnet-5-6-high-1.jsonl", W / "builtin-claude-sonnet-5-6-high-1-comments.jsonl")
free = show("built-in, no limit", E / "judged-builtin123-nolimit.jsonl", E / "builtin123-nolimit.jsonl")
for r, x in enumerate(notes, 1):
    print(f"run {r} with notes minus built-in: no limit {gap(x, free)}, limit 10 {gap(x, limit)}")
for r in (1, 2):
    d = [json.loads(p.read_text()) for p in (W / f"sonnet-high-{r}").glob("*.json")]
    print(f"run {r}: ${statistics.fmean(x['cost_usd'] for x in d):.2f} a review, median {statistics.median(x['duration_seconds'] for x in d) / 60:.1f} min")
