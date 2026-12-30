"""Where the known bugs land in a three- or four-way triage: e17.py EVALUATIONS_JSON LABEL RUN (trial, 2026-12-23).

Matches each golden comment the unjudged entry (sq-lpnew<run>-gate-t) hit to a finding by nearest title, as e16.py
does, and counts each pile's findings of comb/<LABEL>/ that carry one. A golden comment counts once,
in the best pile any of its findings reached. No new scoring calls.
"""
import difflib, json, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
PILES = ("BLOCK", "FIX", "MENTION", "SKIP", "DROP", "UNDECIDED")  # three- and four-way runs
SEVERE = ("critical", "high")
squash = lambda text: " ".join(text.split())
ratio = lambda a, b: difflib.SequenceMatcher(None, a.lower(), b.lower()).ratio()
evaluations, label, run = json.load(open(sys.argv[1])), sys.argv[2], sys.argv[3]
entry = f"sq-lpnew{run}-gate-t"

sent = dict.fromkeys(PILES, 0)
matching = dict.fromkeys(PILES, 0)
goldens: dict[tuple[str, str], tuple[str, str, str]] = {}  # (case, comment) -> (pile, severity, title)
cost, doubtful = 0.0, 0
for url, case in json.loads((HERE / "cases.json").read_text()).items():
    name = f"{case['name']}-lp-new-{run}.json"
    out = json.loads((HERE / "comb" / label / name).read_text())
    findings = json.loads((HERE / "out" / name).read_text())["findings"]
    pile = {i: out["decisions"].get(str(i), ["UNDECIDED"])[0] for i in out["sent"]}
    cost += out["cost_usd"] or 0.0
    for p in pile.values():
        sent[p] += 1
    posted = {i: squash(f["title"]) for i, f in enumerate(findings) if f["severity"].upper() in ("CONCERN", "FAIL")}
    hit = set()
    for golden in evaluations[url][entry]["true_positives"]:
        matched = squash(golden.get("matched_candidate", ""))
        index = max(posted, key=lambda i: ratio(posted[i], matched))
        doubtful += ratio(posted[index], matched) < 0.6
        if index not in pile:
            continue  # a finding the judge is never sent
        hit.add(index)
        key = (case["name"], golden["golden_comment"])
        if key not in goldens or PILES.index(pile[index]) < PILES.index(goldens[key][0]):
            goldens[key] = (pile[index], golden["severity"], posted[index])
    for index in hit:
        matching[pile[index]] += 1

print(f"run {run}, {label}: cost ${cost:.2f}, title matches under 0.6: {doubtful}")
print(f"{'pile':10}{'findings':>9}{'with a known bug':>18}{'known bugs':>12}{'crit+high':>11}")
for p in (p for p in PILES if sent[p]):
    mine = [g for g in goldens.values() if g[0] == p]
    severe = sum(g[1].lower() in SEVERE for g in mine)
    print(f"{p:10}{sent[p]:>9}{matching[p]:>18}{len(mine):>12}{severe:>11}")
for p in (p for p in ("MENTION", "SKIP", "DROP") if sent[p]):
    print(f"\nknown bugs in {p}:")
    for (name, comment), (pile, severity, title) in goldens.items():
        if pile == p:
            print(f"- {name} [{severity}] {title}")
