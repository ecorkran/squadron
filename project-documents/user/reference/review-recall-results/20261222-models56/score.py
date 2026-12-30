"""Score the graded piles: score.py PILE_DIR [SUFFIX]. Flaw tags as ../20261122-reading/score.py. Flaws found per review set, by
what finding the flaw needs and by document kind, then unions with the default reviewer."""
import collections, json, pathlib, re, statistics, sys
HERE = pathlib.Path(__file__).resolve().parent
piles, suffix = pathlib.Path(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else ""
who = json.loads((HERE / (sys.argv[3] if len(sys.argv) > 3 else "map.json")).read_text())
def need(t):
    m = re.search(r"Needs:\s*(.*)$", t, re.S); n = m.group(1).strip().lower() if m else ""
    return "code" if n.startswith(("code", "doc plus the regex")) else "doc" if n.startswith(("doc alone", "document alone")) else "doc+doc"
def material(t):
    m = re.search(r"\*\*VALID\*\*\s*(\(([^)]*)\))?", t); return bool(m) and not m.group(2)
flaws, found = {}, collections.defaultdict(set)
for p in sorted(x for x in piles.iterdir() if x.is_dir()):
    kind = who[f"{p.name}/r01"]["kind"]
    for f in json.loads((p / "flaws.json").read_text())["flaws"]: flaws[(p.name, f["id"])] = (need(f["text"]), material(f["text"]), kind)
    for f in json.loads((p / f"hits{suffix}.json").read_text())["flaws"]:
        for rid, idx in f["hits"].items():
            w = who[f"{p.name}/{rid}"]; key = (w["label"], w["run"]); found[key]
            if idx: found[key].add((p.name, f["id"]))
kinds = sorted({v[2] for v in flaws.values()}); T = lambda i, v: sum(x[i] == v for x in flaws.values())
print(f"{len(flaws)} flaws:", {n: T(0, n) for n in ("code", "doc", "doc+doc")}, "material", T(1, True), {k: T(2, k) for k in kinds})
print(f"{'set':16}{'run':>3}{'all':>5}{'code':>6}{'doc':>5}{'d+d':>5}{'mat':>5}" + "".join(f"{k:>7}" for k in kinds) + f"{'calls':>7}{'finds':>7}{'$/rev':>7}{'sec':>6}")
for (label, run), hit in sorted(found.items()):
    c = lambda i, v: sum(flaws[h][i] == v for h in hit)
    r = [json.loads(f.read_text()) for f in (HERE / "out").glob(f"*-{label}-{run}.json")]; r = [x for x in r if x["model"].startswith("claude")]
    print(f"{label:16}{run:>3}{len(hit):>5}{c(0,'code'):>6}{c(0,'doc'):>5}{c(0,'doc+doc'):>5}{c(1,True):>5}" + "".join(f"{c(2,k):>7}" for k in kinds)
          + f"{statistics.median(x['tool_calls_made'] or 0 for x in r):>7.0f}{statistics.mean(sum(f['severity'] in ('CONCERN','FAIL') for f in x['findings']) for x in r):>7.1f}{statistics.mean(x['cost_usd'] or 0 for x in r):>7.2f}{statistics.median(x.get('duration_seconds') or 0 for x in r):>6.0f}")
base = found[("haiku55-xhigh", 1)]
for k, hit in sorted(found.items()):
    if k != ("haiku55-xhigh", 1): print(f"haiku + {k[0]} run {k[1]}: {len(base | hit)}")
for l in ("opus56-high", "sonnet56-high"): print(l, "both runs:", len(found[(l, 1)] | found[(l, 2)]))
