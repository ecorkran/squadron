"""Add one squadron entry to the harness's benchmark_data.json: convert.py DATA_JSON TOOL_NAME REVIEWER[,REVIEWER] [COMB_ALIAS|-] [SEVERITIES] [title|full] [CATEGORIES] [--disputed].

The entry's comments are the CONCERN and FAIL findings of the named reviewers (after the comb, when one is given),
one comment per finding with its path and line. SEVERITIES (default CONCERN,FAIL) widens what is sent;
"title" sends each finding's title alone, so the harness's issue extractor sees one claim per finding. A PR where any named reviewer has no output is left out and reported.
--disputed also sends the rows of each review's "Disputed" table (out/<...>.md), as location and title.
"""
import json, os, pathlib, re, sys
HERE = pathlib.Path(__file__).resolve().parent

def disputed_rows(text):
    """(location, title) of each row of the table whose last column is "Disputed by", cell escaping undone."""
    columns, rows = None, []
    for line in text.splitlines():
        # A separator follows a space; a pipe inside a cell follows a backslash.
        cells = [re.sub(r"\\([\\|\[#])", r"\1", c.strip()) for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
        if cells and cells[-1] == "Disputed by":
            columns = cells
        elif columns and not cells:
            columns = None
        elif columns and not all(set(c) <= set("-") for c in cells):
            row = dict(zip(columns, cells, strict=True))
            rows.append((row["Location"], row["Title"]))
    return rows

def comment(location, body):
    m = re.match(r"\s*`?([^:`\s]+):(\d+)", location or "")
    return {"path": m.group(1) if m else None, "line": int(m.group(2)) if m else None, "body": body}

with_disputed = "--disputed" in sys.argv
sys.argv = [a for a in sys.argv if a != "--disputed"]
unknown = [a for a in sys.argv[1:] if a.startswith("--")]
if unknown:
    sys.exit(f"unknown option: {unknown[0]}")
data_path, tool, reviewers = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3].split(",")
comb = sys.argv[4] if len(sys.argv) > 4 and sys.argv[4] != "-" else None
ACTED_ON = tuple(sys.argv[5].upper().split(",")) if len(sys.argv) > 5 else ("CONCERN", "FAIL")
title_only = len(sys.argv) > 6 and sys.argv[6] == "title"
categories = set(sys.argv[7].split(",")) if len(sys.argv) > 7 else None  # keep only findings the reviewer filed under these categories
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
        findings = json.loads(path.read_text())["findings"]
        kept = set(json.loads(combs[n].read_text())["kept"]) if comb else None
        for i, f in enumerate(findings):
            if str(f.get("severity", "")).upper() not in ACTED_ON or (kept is not None and i not in kept) or (categories is not None and str(f.get("category")) not in categories):
                continue
            review_comments.append(comment(str(f.get("location") or ""), f["title"] if title_only else f"{f['title']}\n\n{f['description']}"))
    review_comments += [comment(location, title) for path in sections for location, title in disputed_rows(path.read_text())]
    entry["reviews"].append({"tool": tool, "repo_name": case["name"], "pr_url": url, "review_comments": review_comments})
    added += 1; comments += len(review_comments)
partial = data_path.with_name(data_path.name + ".part")
partial.write_text(json.dumps(data, indent=1))
os.replace(partial, data_path)  # a killed run leaves the harness data whole
print(f"{tool}: {added} PRs, {comments} comments ({comments / max(1, added):.1f} per PR); left out: {len(missing)}", *missing[:5], sep="\n")
