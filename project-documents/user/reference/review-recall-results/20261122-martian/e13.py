"""Two code-template versions on the public set: e13.py HARNESS_MODEL_DIR OLD_LABEL NEW_LABEL RUNS

Reads the judge's verdicts on the entries sq-<tag><run>-t, where <tag> is "lpold" for OLD_LABEL and "lpnew" for NEW_LABEL,
and each run's review JSON in out/. Scores are the strict profile of e11.py, every finding raised counted (the JSON
`findings` and `outside_change`). For each run: recall, precision, hits, false flags, critical+high; for each template the
mean over the runs and the spread. For the NEW_LABEL runs: how many findings the round rules moved outside the change and
which of those matched a golden comment (by the matched candidate's title, when no gating finding of that PR has it).
Written for slice 954 (D9).
"""
import json, pathlib, statistics, sys
HERE = pathlib.Path(__file__).resolve().parent
STRICT = {"bug", "security", "concurrency", "data", "api"}
SEVERE = {"Critical", "High"}
squash = lambda text: " ".join(text.split())
ev = json.load(open(pathlib.Path(sys.argv[1]) / "evaluations.json")); cases = json.load(open(HERE / "cases.json"))
labels = {"lpold": sys.argv[2], "lpnew": sys.argv[3]}; runs = [int(r) for r in sys.argv[4].split(",")]

def score(entry):
    missing = [url for url in cases if entry not in ev[url]]
    errors = [url for url in cases if entry in ev[url] and ev[url][entry].get("errors_count")]
    if missing or errors:
        sys.exit(f"{entry}: {len(missing)} PRs not judged, {len(errors)} judged with errors; fix the judge run first")
    judged = [ev[url][entry] for url in cases if not ev[url][entry].get("skipped")]
    hits = [g for r in judged for g in r["true_positives"] if g.get("category") in STRICT]
    missed = [g for r in judged for g in r["false_negatives"] if g.get("category") in STRICT]
    false = sum(len(r["false_positives"]) for r in judged)
    severe = sum(g["severity"] in SEVERE for g in hits); severe_all = severe + sum(g["severity"] in SEVERE for g in missed)
    return {"recall": len(hits) / (len(hits) + len(missed)), "precision": len(hits) / (len(hits) + false), "hits": len(hits),
            "of": len(hits) + len(missed), "false": false, "severe": severe, "severe_all": severe_all, "PRs": len(judged)}

print(f"{'entry':14}{'recall':>8}{'precision':>11}{'hits':>6}{'of':>5}{'false flags':>13}{'crit+high':>11}{'PRs':>5}")
means = {}
for tag, label in labels.items():
    rows = []
    for run in runs:
        row = score(f"sq-{tag}{run}-t"); rows.append(row)
        print(f"{f'{tag} run {run}':14}{row['recall']:>8.1%}{row['precision']:>11.1%}{row['hits']:>6}{row['of']:>5}{row['false']:>13}{f'{row['severe']}/{row['severe_all']}':>11}{row['PRs']:>5}")
    recalls = [r["recall"] for r in rows]
    means[tag] = statistics.mean(recalls)
    print(f"{tag} ({label}): mean recall {means[tag]:.1%}, spread {max(recalls) - min(recalls):.1%} over {len(runs)} runs; mean precision {statistics.mean(r['precision'] for r in rows):.1%}")
print(f"\nmean recall, new minus old: {means['lpnew'] - means['lpold']:+.1%}")

print(f"\nfindings the round rules moved outside the change, {labels['lpnew']} runs:")
for run in runs:
    entry = f"sq-lpnew{run}-t"; moved = matched = 0; lines = []
    for url, case in cases.items():
        review = json.loads((HERE / "out" / f"{case['name']}-{labels['lpnew']}-{run}.json").read_text())
        gating = {squash(f["title"]) for f in review["findings"] if str(f.get("severity", "")).upper() in ("CONCERN", "FAIL")}
        outside = {squash(f["title"]): f for f in review.get("outside_change", []) if str(f.get("severity", "")).upper() in ("CONCERN", "FAIL")}
        moved += len(outside)
        for g in ev[url][entry]["true_positives"]:
            title = squash(g.get("matched_candidate", ""))
            if title in outside and title not in gating:
                matched += 1; lines.append(f"  {url}: [{g['severity']}, {g.get('category')}] golden: {squash(g['golden_comment'])[:110]} | moved ({outside[title]['reason']}): {title[:80]}")
    print(f"run {run}: {moved} moved, {matched} matched a golden comment")
    print(*lines, sep="\n")
