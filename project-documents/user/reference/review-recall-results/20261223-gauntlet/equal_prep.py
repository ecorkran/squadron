"""Comments with everything each reviewer wrote: ours with NOTE findings, the built-in with its nits and no limit."""
import json, pathlib, sys, collections
G=pathlib.Path.home()/".config/squadron/gauntlet-20261223"; M=pathlib.Path(sys.argv[1]); E=G/"equal"
sev=collections.Counter()
def ours(cases, path_of, out):
    n=c=0; cost=0
    with out.open("w") as f:
        for url,case in cases.items():
            p=path_of(case)
            if not p.exists(): print("missing",p.name); continue
            r=json.loads(p.read_text()); n+=1; cost+=r.get("cost_usd") or 0
            for g in (r["findings"], r.get("outside_change") or []):
                for x in g:
                    s=str(x["severity"]).upper(); sev[s]+=1
                    if s in ("CONCERN","FAIL","NOTE"):
                        c+=1; f.write(json.dumps({"pull_request":url,"text":f"{x['title']}\n\n{x['description']}"})+"\n")
    print(out.name,n,"reviews",c,"comments",f"${cost/max(n,1):.2f}")
w=json.loads((G/"work/cases.json").read_text()); ours(w,lambda c:G/"work/sonnet-high-1"/f"{c['name']}.json",E/"ours123.jsonl")
m=json.loads((M/"cases.json").read_text())
for r in (1,2): ours(m,lambda c:M/"out"/f"{c['name']}-sonnet56-high-{r}.json",E/f"ours50-{r}.jsonl")
capped=json.loads((G/"capped/cases.json").read_text()); print("capped cases",len(capped)); print(sev)
for lab in (G/"work/builtin-claude-sonnet-5-6-high-1",G/"capped/builtin-claude-sonnet-5-6-high-all"):
    rs=[json.loads(p.read_text()) for p in lab.glob("*.json")]; print(lab.name,len(rs),f"${sum(x['cost_usd'] or 0 for x in rs)/len(rs):.3f}",sum(len(x["findings"]) for x in rs))
b=json.loads((G/"batch123/bugs.json").read_text()); x=json.loads((G/"crossjudge/bugs.json").read_text()); print(len(b),sum(map(len,b.values())),len(x),sum(map(len,x.values())))
print("url match", len(set(b)&set(w)), len(set(x)&set(m)))
