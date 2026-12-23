"""What the PR judge dropped on the public set: e16.py EVALUATIONS_JSON (slice 389, D10).

For each run: the findings sent to the judge, dropped and undecided (from comb/judge-sol-r/), dropped `fail` findings, and
the judge calls' cost. Then every dropped finding that matched a golden comment in the run's unjudged entry
(sq-lpnew<run>-gate-t), with both severities, the golden comment's category, the judge's reason, and whether the judged
entry still hit that comment through another finding.

The harness's extract step rewords about half the titles it is given, so the exact title match e13.py uses misses them.
Here a matched candidate is the finding of that PR whose title is nearest to it (difflib ratio, 1.00 when identical). Each
listed finding shows the ratio, and matches under CHECK_BELOW are listed separately to be read by hand.
"""
import difflib, json, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
COMB = HERE / "comb" / "judge-sol-r"
RUNS = (1, 2)
CHECK_BELOW = 0.6
squash = lambda text: " ".join(text.split())
ratio = lambda a, b: difflib.SequenceMatcher(None, a.lower(), b.lower()).ratio()
ev = json.load(open(sys.argv[1]))
cases = json.load(open(HERE / "cases.json"))

for run in RUNS:
    unjudged_entry, judged_entry = f"sq-lpnew{run}-gate-t", f"sq-lpnew{run}-judged-t"
    sent = dropped = undecided = dropped_fail = reworded = 0
    cost = 0.0
    unreported = 0
    lines, doubtful = [], []
    for url, case in cases.items():
        name = f"{case['name']}-lp-new-{run}.json"
        comb = json.loads((COMB / name).read_text())
        findings = json.loads((HERE / "out" / name).read_text())["findings"]
        reasons = {comb["refs"][ref]: reason for ref, (verdict, reason) in comb["decisions"].items() if verdict == "DROP"}
        sent += len(comb["refs"])
        undecided += len(comb["unjudged"])
        dropped += len(reasons)
        dropped_fail += sum(findings[i]["severity"].upper() == "FAIL" for i in reasons)
        cost += comb["cost_usd"] or 0.0
        unreported += comb["cost_usd"] is None
        # The entry holds the CONCERN and FAIL findings only.
        posted = {i: squash(f["title"]) for i, f in enumerate(findings) if f["severity"].upper() in ("CONCERN", "FAIL")}
        still_hit = {g["golden_comment"] for g in ev[url][judged_entry]["true_positives"]}
        for golden in ev[url][unjudged_entry]["true_positives"]:
            matched = squash(golden.get("matched_candidate", ""))
            index = max(posted, key=lambda i: ratio(posted[i], matched))
            score = ratio(posted[index], matched)
            reworded += score < 1
            if score < CHECK_BELOW:
                state = "dropped" if index in reasons else "kept"
                doubtful.append(f"- {case['name']} {score:.2f} ({state}) candidate: {matched}\n  finding: {posted[index]}")
            if index not in reasons:
                continue
            state = "still hit by another finding" if golden["golden_comment"] in still_hit else "lost"
            lines.append(
                f"- {case['name']} [{findings[index]['severity']}] {posted[index]} (title match {score:.2f})\n"
                f"  golden [{golden['severity']}, {golden.get('category')}]: {squash(golden['golden_comment'])}\n"
                f"  judge: {reasons[index]}\n  in the judged entry: {state}"
            )
    cost_note = f", {unreported} calls with no cost reported" if unreported else ""
    print(f"run {run}: sent {sent}, dropped {dropped} ({dropped_fail} fail), undecided {undecided}, judge cost ${cost:.2f}{cost_note}")
    print(f"dropped findings that matched a golden comment: {len(lines)} (golden matches whose title was reworded: {reworded})")
    print(*lines, sep="\n")
    print(f"matches under {CHECK_BELOW}, to read by hand: {len(doubtful)}")
    print(*doubtful, sep="\n")
    print()
