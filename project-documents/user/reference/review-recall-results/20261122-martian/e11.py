"""The verified recipe on the public set, with and without its disputed findings: e11.py HARNESS_MODEL_DIR

Reads the judge's verdicts on sq-verified-t (the gating findings) and sq-verified-all-t (those and the disputed ones),
and the saved Recipe sections of the same 50 reviews. Scores are the strict profile. A disputed finding is traced to
a golden comment of any type by closest title, as e10.py traces. Written for slice 953 (D8).
"""
import difflib, json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from recipe_sections import disputed_rows, print_verify_totals
LABEL = "haiku-line-pass-verified"
GATING, ALL = "sq-verified-t", "sq-verified-all-t"
STRICT = {"bug", "security", "concurrency", "data", "api"}
SEVERE = {"Critical", "High"}
ev = json.load(open(pathlib.Path(sys.argv[1]) / "evaluations.json")); cases = json.load(open(HERE / "cases.json"))
output = lambda case, suffix: HERE / "out" / f"{case['name']}-{LABEL}-1{suffix}"  # "cal.com" holds a dot
sections = {url: output(case, ".md").read_text() for url, case in cases.items()}

print(f"{'entry':20}{'recall':>8}{'precision':>11}{'hits':>6}{'of':>5}{'false flags':>13}{'crit+high':>11}{'PRs':>5}")
for entry in (GATING, ALL):
    judged = [ev[url][entry] for url in cases if entry in ev[url] and not ev[url][entry].get("skipped")]
    hits = [g for r in judged for g in r["true_positives"] if g.get("category") in STRICT]
    missed = [g for r in judged for g in r["false_negatives"] if g.get("category") in STRICT]
    false = sum(len(r["false_positives"]) for r in judged)
    severe = sum(g["severity"] in SEVERE for g in hits); severe_all = severe + sum(g["severity"] in SEVERE for g in missed)
    total = len(hits) + len(missed)
    print(f"{entry:20}{len(hits) / total:>8.1%}{len(hits) / (len(hits) + false):>11.1%}{len(hits):>6}{total:>5}{false:>13}{f'{severe}/{severe_all}':>11}{len(judged):>5}")

matched_by = {entry: {(url, g["golden_comment"]) for url in cases for g in ev[url].get(entry, {}).get("true_positives", []) if g.get("category") in STRICT} for entry in (GATING, ALL)}
print(f"strict golden comments only {ALL} matched: {len(matched_by[ALL] - matched_by[GATING])}; only {GATING} matched: {len(matched_by[GATING] - matched_by[ALL])}")

print()
print_verify_totals(list(sections.values()))

print("\ndisputed findings that matched a golden comment (any type):")
matched = 0
for url, case in cases.items():
    disputed = disputed_rows(sections[url])
    if not disputed or ALL not in ev[url]:
        continue
    findings = json.loads(output(case, ".json").read_text())["findings"]
    pool = [(f["title"], None) for f in findings if str(f.get("severity", "")).upper() in ("CONCERN", "FAIL")]
    pool += [(row["Title"], row) for row in disputed]
    closest = lambda text: max(pool, key=lambda p: difflib.SequenceMatcher(None, text.lower(), p[0].lower()).ratio())
    still_found = {g["golden_comment"] for g in ev[url].get(GATING, {}).get("true_positives", [])}
    for hit in ev[url][ALL]["true_positives"]:
        row = closest(hit["matched_candidate"])[1]
        if row is None:
            continue
        matched += 1
        print(f"\n  {url}\n  finding: {row['Title']}\n  golden ({hit.get('severity')}, {hit.get('category')}): {hit['golden_comment']}")
        print(f"  also matched by a gating finding: {'yes' if hit['golden_comment'] in still_found else 'no'}")
        print(f"  disputed by: {row['Disputed by']}")
print(f"\n{matched} disputed findings matched a golden comment")
