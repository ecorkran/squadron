"""Recall, precision and pairwise unions of any judged entries, strict profile of e11.py: e14.py EVALUATIONS_JSON ENTRY [ENTRY ...] (2026-12-16)."""
import json, pathlib, sys
R = str(pathlib.Path(__file__).resolve().parent) + "/"
ev=json.load(open(sys.argv[1])); cases=json.load(open(R+"cases.json"))
ST={"bug","security","concurrency","data","api"}; hs={}
for e in sys.argv[2:]:
    miss=[u for u in cases if e not in ev[u]]; err=[u for u in cases if e in ev[u] and ev[u][e].get("errors_count")]
    J=[(u,ev[u][e]) for u in cases if e in ev[u] and not ev[u][e].get("skipped")]
    h=[(u,g) for u,r in J for g in r["true_positives"] if g.get("category") in ST]; m=[g for u,r in J for g in r["false_negatives"] if g.get("category") in ST]
    f=sum(len(r["false_positives"]) for u,r in J); n=len(h)+len(m); sev=lambda gs:sum(g["severity"] in("Critical","High") for g in gs)
    hs[e]={(u,g["golden_comment"]) for u,g in h}
    print(f"{e:18} recall {len(h)/n:.1%} prec {len(h)/(len(h)+f):.1%} hits {len(h)}/{n} false {f} crit+high {sev([g for u,g in h])}/{sev([g for u,g in h])+sev(m)} PRs {len(J)} missing {len(miss)} errors {len(err)}")
for a in hs:
    for b in hs:
        if a<b: print("union",a,b,len(hs[a]|hs[b]))
