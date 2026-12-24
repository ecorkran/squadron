"""Run one squadron code reviewer over every sandbox: review.py SQ WORK_DIR ALIAS RUN JOBS [CASE_LIMIT]; skips reviews that exist.

Then writes WORK_DIR/ALIAS-RUN-comments.jsonl for judge.py: every CONCERN and FAIL finding of the review, those the round
rules moved outside the change included, as title and description. Provider keys come from the environment.
"""
import concurrent.futures, json, os, pathlib, re, subprocess, sys, time
SQ, WORK, ALIAS, RUN, JOBS = sys.argv[1], pathlib.Path(sys.argv[2]).resolve(), sys.argv[3], sys.argv[4], int(sys.argv[5])
LIMIT = int(sys.argv[6]) if len(sys.argv) > 6 else None
OUT = WORK / f"{ALIAS}-{RUN}"; OUT.mkdir(exist_ok=True)
ENV = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_CODE_OAUTH_TOKEN", "ANTHROPIC_API_KEY")}
cases = dict(list(json.loads((WORK / "cases.json").read_text()).items())[:LIMIT])
def one(case):
    out = OUT / f"{case['name']}.json"
    if out.exists() and out.stat().st_size:
        return None
    start = time.time()
    with (OUT / f"{case['name']}.log").open("w") as log:
        subprocess.run([SQ, "review", "code", "--diff", case["base_local"], "--model", ALIAS, "--no-save", "-v", "--output", "file", "--output-path", str(out), "--cwd", "."],
                       cwd=case["sandbox"], env=ENV, stdout=log, stderr=subprocess.STDOUT)  # exits non-zero on a FAIL verdict
    return f"{'done' if out.exists() else 'NO OUTPUT'} {case['name']} {time.time() - start:.0f}s"
with concurrent.futures.ThreadPoolExecutor(JOBS) as pool:
    for line in pool.map(one, cases.values()):
        if line:
            print(line, flush=True)
reviews = rows = 0; cost = seconds = 0.0
with (WORK / f"{ALIAS}-{RUN}-comments.jsonl").open("w") as f:
    for url, case in cases.items():
        path = OUT / f"{case['name']}.json"
        if not path.exists():
            continue
        r = json.loads(path.read_text()); reviews += 1; cost += r.get("cost_usd") or 0; seconds += r.get("duration_seconds") or 0
        for outside, group in ((False, r["findings"]), (True, r.get("outside_change") or [])):
            for x in group:
                if str(x["severity"]).upper() in ("CONCERN", "FAIL"):
                    m = re.match(r"\s*`?([^:`\s]+):(\d+)", x.get("location") or ""); rows += 1
                    f.write(json.dumps({"pull_request": url, "path": m and m[1], "line": m and int(m[2]), "outside": outside, "category": x.get("category"), "text": f"{x['title']}\n\n{x['description']}"}) + "\n")
print(f"{reviews} of {len(cases)} reviews, {rows} comments, ${cost:.2f} list, mean {seconds / max(1, reviews):.0f}s")
