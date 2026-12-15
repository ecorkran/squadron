"""Hits on the ten original cases for one review label: ten_case_hits.py LABEL LABELS_JSON [RUNS] [--list]

Reads ten-cases.json, out/<case>-<LABEL>-<run>.json and LABELS_JSON, which has the shape of ten-cases-labels.json: one
entry (case, run, title, disputed, label, reason) for every CONCERN and FAIL finding the reviewer raised, where "raised"
is the review's JSON `findings` plus its `outside_change` (slice 954 D9, the same basis as convert.py --outside). The
label is a bug id of the case or adjacent, real, style, wrong or not-a-hit (not a hit, not graded further), by the runbook's "Scoring" rules. RUNS is a comma list
(default 1,2,3). Entries with `disputed: true` are ignored, so on a verified recipe this is e12.py's "without disputed"
view. `--list` prints each finding to label, as JSON, and exits. Written for slice 954 (D9).
"""
import collections, json, pathlib, re, sys
HERE = pathlib.Path(__file__).resolve().parent
OTHER_LABELS = ("adjacent", "real", "style", "wrong", "not-a-hit")  # not-a-hit: not a hit, not graded further (the D9 rule scores hits only)
GATING = ("CONCERN", "FAIL")

def squash(title):
    return " ".join(title.split())

def raised(review):
    """(finding, outside) for every CONCERN and FAIL finding of one review's JSON."""
    for outside, found in ((False, review["findings"]), (True, review.get("outside_change", []))):
        for f in found:
            if str(f.get("severity", "")).upper() in GATING:
                yield f, outside

args = [a for a in sys.argv[1:] if a != "--list"]
if len(args) not in (2, 3):
    sys.exit(__doc__)
label, labels_path = args[0], pathlib.Path(args[1])
runs = tuple(int(r) for r in args[2].split(",")) if len(args) == 3 else (1, 2, 3)
cases = json.load(open(HERE / "ten-cases.json"))
case_dir = HERE.parents[1] / "review-recall-cases"
bugs = {name: re.findall(r"^- id: (\S+)", (case_dir / f"{name}.yaml").read_text(), re.M) for name in cases}

found, listing = collections.Counter(), []
for name in cases:
    for run in runs:
        path = HERE / "out" / f"{name}-{label}-{run}.json"
        if not path.exists():
            sys.exit(f"no output: {path}")
        for f, outside in raised(json.loads(path.read_text())):
            found[(name, run, squash(f["title"]))] += 1
            listing.append({"case": name, "run": run, "title": f["title"], "location": f.get("location"),
                            "outside_change": outside, "description": f["description"]})
if "--list" in sys.argv:
    print(json.dumps(listing, indent=1))
    sys.exit(0)

labels = [e for e in json.load(open(labels_path)) if not e["disputed"] and e["run"] in runs]
key = lambda entry: (entry["case"], entry["run"], squash(entry["title"]))
labelled = collections.Counter(map(key, labels))
bad = [e for e in labels if e["label"] not in (*bugs[e["case"]], *OTHER_LABELS) or not e["reason"].strip()]
missing, extra = found - labelled, labelled - found
if bad or missing or extra:
    sys.exit("\n".join([*(f"bad label: {e}" for e in bad), *(f"unlabelled: {k}" for k in missing), *(f"no such finding: {k}" for k in extra)]))

total_bugs = sum(map(len, bugs.values()))
hits = {(e["case"], e["label"], e["run"]) for e in labels if e["label"] in bugs[e["case"]]}
count = collections.Counter(e["label"] if e["label"] in OTHER_LABELS else "hit" for e in labels)
print(f"{label}: {len(labels)} findings, every one labelled once")
print("hits by run: " + " ".join(f"run {run} {sum(r == run for _, _, r in hits)}/{total_bugs}" for run in runs))
print(f"hits summed over {len(runs)} runs: {len(hits)}; bugs ever hit: {len({(c, b) for c, b, _ in hits})}/{total_bugs}")
print(f"other labels: {dict((x, count[x]) for x in OTHER_LABELS)}")
