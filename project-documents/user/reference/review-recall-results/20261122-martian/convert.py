"""Add one squadron entry to the harness's benchmark_data.json: convert.py DATA_JSON TOOL_NAME REVIEWER[,REVIEWER] [COMB_ALIAS|-] [SEVERITIES] [title|full] [CATEGORIES] [--disputed] [--outside].

The entry's comments are the CONCERN and FAIL findings of the named reviewers (after the comb, when one is given),
one comment per finding with its path and line. SEVERITIES (default CONCERN,FAIL) widens what is sent;
"title" sends each finding's title alone, so the harness's issue extractor sees one claim per finding. A PR where any named reviewer has no output is left out and reported.
--disputed also sends the rows of each review's "Disputed" table (out/<...>.md), as location and title.
--outside also sends each review's JSON `outside_change` findings, the ones a code review's round rules moved out of the gate
(slice 954), so the entry holds every finding the reviewer raised. Not with a COMB_ALIAS: a comb decides on `findings` only.
"""
import json, os, pathlib, re, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))  # also under python3 -I, which leaves the script's directory off the path
from recipe_sections import disputed_rows

def comment(location, body):
    m = re.match(r"\s*`?([^:`\s]+):(\d+)", location or "")
    return {"path": m.group(1) if m else None, "line": int(m.group(2)) if m else None, "body": body}

with_disputed = "--disputed" in sys.argv
with_outside = "--outside" in sys.argv
sys.argv = [a for a in sys.argv if a not in ("--disputed", "--outside")]
unknown = [a for a in sys.argv[1:] if a.startswith("--")]
if unknown:
    sys.exit(f"unknown option: {unknown[0]}")
data_path, tool, reviewers = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3].split(",")
comb = sys.argv[4] if len(sys.argv) > 4 and sys.argv[4] != "-" else None
if comb and with_outside:
    sys.exit("--outside does not combine with a COMB_ALIAS")
ACTED_ON = tuple(sys.argv[5].upper().split(",")) if len(sys.argv) > 5 else ("CONCERN", "FAIL")
title_only = len(sys.argv) > 6 and sys.argv[6] == "title"
categories = set(sys.argv[7].split(",")) if len(sys.argv) > 7 else None  # keep only findings the reviewer filed under these categories
def wanted(severity, category):
    """SEVERITIES and CATEGORIES, for a review's findings and its disputed rows alike."""
    return str(severity).upper() in ACTED_ON and (categories is None or str(category) in categories)

data = json.load(open(data_path)); cases = json.load(open(HERE / "cases.json"))
added = comments = 0; missing = []
for url, entry in data.items():
    entry["reviews"] = [r for r in entry["reviews"] if r["tool"] != tool]
    case = cases.get(url)
    outs = [HERE / "out" / f"{case['name']}-{r.split(':')[0]}-{(r.split(':') + ['1'])[1]}.json" for r in reviewers] if case else []  # a reviewer is LABEL or LABEL:RUN
    combs = [HERE / "comb" / comb / p.name for p in outs] if comb else []
    sections = [p.with_suffix(".md") for p in outs] if with_disputed else []
    if not case or not all(p.exists() for p in outs + combs + sections):
        missing.append(url); continue
    review_comments = []
    for n, path in enumerate(outs):
        review = json.loads(path.read_text())
        findings = review["findings"] + (review.get("outside_change", []) if with_outside else [])
        kept = set(json.loads(combs[n].read_text())["kept"]) if comb else None
        for i, f in enumerate(findings):
            if not wanted(f.get("severity", ""), f.get("category")) or (kept is not None and i not in kept):
                continue
            review_comments.append(comment(str(f.get("location") or ""), f["title"] if title_only else f"{f['title']}\n\n{f['description']}"))
    review_comments += [comment(row["Location"], row["Title"]) for path in sections for row in disputed_rows(path.read_text()) if wanted(row["Severity"], row["Category"])]
    entry["reviews"].append({"tool": tool, "repo_name": case["name"], "pr_url": url, "review_comments": review_comments})
    added += 1; comments += len(review_comments)
partial = data_path.with_name(data_path.name + ".part")
partial.write_text(json.dumps(data, indent=1))
os.replace(partial, data_path)  # a killed run leaves the harness data whole
print(f"{tool}: {added} PRs, {comments} comments ({comments / max(1, added):.1f} per PR); left out: {len(missing)}", *missing[:5], sep="\n")
