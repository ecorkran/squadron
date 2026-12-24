"""Score judged runs beside the published reviewers, on the pull requests every run covers.

Usage: score.py GAUNTLET_REPO WORK_DIR LABEL=JUDGED.jsonl ...   (LABEL is the review directory under WORK_DIR, e.g. haiku-line-pass-1)
"""
import json, pathlib, random, statistics, sys
REPO, WORK = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
prs = {p["url"]: p for p in json.loads((REPO / "bench/final-test/results.json").read_text())["pull_requests"]}
cases = json.loads((WORK / "cases.json").read_text())
runs, reviews = {}, {}
for arg in sys.argv[3:]:
    label, path = arg.split("=", 1)
    reviews[label] = {u: json.loads(p.read_text()) for u, c in cases.items() if (p := WORK / label / f"{c['name']}.json").exists()}
    rows = [json.loads(l) for l in open(path)]
    asked = {(r["url"], r["bug"], r["comment"]) for r in rows}
    n = {u: 0 for u in reviews[label]}
    for l in open(WORK / f"{label}-comments.jsonl"):
        n[json.loads(l)["pull_request"]] += 1
    missing = [u for u in n if any((u, b, c) not in asked for b in range(len(prs[u]["bugs"])) for c in range(n[u]))]
    for u in missing:
        reviews[label].pop(u)  # not fully judged
    runs[label] = {u: {"found": {r["bug"] for r in rows if r["url"] == u and r["match"]}, "matched": len({r["comment"] for r in rows if r["url"] == u and r["match"]}), "comments": n[u]} for u in reviews[label]}
    print(f"{label}: {len(reviews[label])} reviews scored, {len(missing)} not fully judged")
urls = [u for u in prs if all(u in r for r in runs.values())]
total = sum(len(prs[u]["bugs"]) for u in urls)
found = {k: {u: v[u]["found"] for u in urls} for k, v in runs.items()}
for k in ("built-in", "rebuilt", "v4.0"):
    found[k] = {u: set(prs[u]["reviews"][k]["found_sol"]) for u in urls}
count = lambda f, keep=lambda b: True: sum(keep(prs[u]["bugs"][i]) for u in urls for i in f[u])
def gap(a, b):
    rnd = random.Random(625); s = []
    for _ in range(5000):
        d = rnd.choices(urls, k=len(urls)); s.append(100 * sum(len(a[u]) - len(b[u]) for u in d) / sum(len(prs[u]["bugs"]) for u in d))
    s.sort(); return f"{100 * (count(a) - count(b)) / total:+.1f} ({s[125]:+.1f} to {s[-126]:+.1f})"
groups = {g: (lambda b, g=g: b["severity"] == g) for g in ("high", "medium", "low")} | {"independent": lambda b: b["independent"]}
print(f"{len(urls)} pull requests, {total} bugs;", {g: sum(map(k, (b for u in urls for b in prs[u]["bugs"]))) for g, k in groups.items()})
for k, f in found.items():
    if k in runs:
        r = [reviews[k][u] for u in urls]; c = sum(runs[k][u]["comments"] for u in urls); m = sum(runs[k][u]["matched"] for u in urls)
        usd, sec = statistics.fmean(x["cost_usd"] or 0 for x in r), statistics.median(x["duration_seconds"] for x in r)
    else:
        r = [prs[u]["reviews"][k] for u in urls]; c = sum(x["comments"] for x in r); usd, sec = statistics.fmean(x["price_usd"] for x in r), statistics.median(x["seconds"] for x in r)
        m = sum(1 for l in open(REPO / "bench/final-test/comments.jsonl") if (q := json.loads(l))["reviewer"] == k and q["pull_request"] in set(urls) and q["found_sol"])
    print(f"{k}: found {count(f)} = {100 * count(f) / total:.1f}%, matching comments {m}/{c} = {100 * m / c:.0f}%, {c / len(urls):.1f} a PR, ${usd:.2f}, median {sec / 60:.1f} min,", {g: count(f, keep) for g, keep in groups.items()})
for k in runs:
    union = {u: found[k][u] | found["built-in"][u] for u in urls}
    print(f"{k} minus built-in: {gap(found[k], found['built-in'])}; both together {count(union)} = {100 * count(union) / total:.1f}%")
