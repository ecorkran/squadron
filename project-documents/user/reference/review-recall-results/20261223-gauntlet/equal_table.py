"""Squadron and the built-in review counted the same way, from stored judge replies (RESULTS.md section 25)."""
import json, pathlib, random
G=pathlib.Path.home()/".config/squadron/gauntlet-20261223"; E=G/"equal"; X=G/"crossjudge"
def load(judged, comments, bugs):
    b=json.loads(bugs.read_text()); f={}; m=0
    for r in map(json.loads,open(judged)):
        f[r["url"]]={i for i,v in r["found"].items() if v}; m+=len({n for v in r["found"].values() for n in v})
    c=sum(1 for _ in open(comments)); return b,f,m,c
def show(name,*a):
    b,f,m,c=load(*a); n=sum(map(len,f.values())); print(f"{name:34} {n}/{sum(map(len,b.values()))} bugs  {m}/{c} = {100*m/c:.0f}% match  {c/len(b):.1f} a PR"); return b,f
B=G/"batch123/bugs.json"; W=G/"work"
print("123 PRs, judge 2")
show("ours, no notes",G/"batch123/sonnet-high-1.jsonl",W/"sonnet-high-1-comments.jsonl",B)
b,o=show("ours, with notes",E/"judged-ours123.jsonl",E/"ours123.jsonl",B)
_,l=show("built-in, limit 10",G/"batch123/builtin-claude-sonnet-5-6-high-1.jsonl",W/"builtin-claude-sonnet-5-6-high-1-comments.jsonl",B)
_,n=show("built-in, no limit",E/"judged-builtin123-nolimit.jsonl",E/"builtin123-nolimit.jsonl",B)
def gap(b,x,y):
    u=list(b); r=random.Random(625); s=[]
    for _ in range(5000):
        d=r.choices(u,k=len(u)); s.append(100*sum(len(x.get(k,()))-len(y.get(k,())) for k in d)/sum(len(b[k]) for k in d))
    s.sort(); t=sum(map(len,b.values())); return f"{100*(sum(map(len,x.values()))-sum(map(len,y.values())))/t:+.1f} ({s[125]:+.1f} to {s[-126]:+.1f})"
print("ours with notes minus limit 10",gap(b,o,l)); print("ours with notes minus no limit",gap(b,o,n))
print("50 PRs, judge 2"); B=X/"bugs.json"; A=X/"all"; ob=[]
for r in (1,2):
    show(f"ours run {r}, no notes",A/f"judged-sonnet56-high-{r}.jsonl",A/f"sonnet56-high-{r}.jsonl",B)
    b,q=show(f"ours run {r}, with notes",E/f"judged-ours50-{r}.jsonl",E/f"ours50-{r}.jsonl",B); ob.append(q)
show("built-in, limit 10",A/"judged-builtin-sonnet56-high-1.jsonl",A/"builtin-sonnet56-high-1.jsonl",B)
_,n=show("built-in, no limit",A/"judged-builtin-sonnet56-high-nolimit-1.jsonl",A/"builtin-sonnet56-high-nolimit-1.jsonl",B)
for r,q in enumerate(ob,1): print(f"ours run {r} with notes minus no limit",gap(b,q,n))
g=lambda p:[json.loads(x.read_text())["cost_usd"] or 0 for x in p]
w=[p for p in (W/"builtin-claude-sonnet-5-6-high-1").glob("*.json")]; c={p.name:p for p in (G/"capped/builtin-claude-sonnet-5-6-high-all").glob("*.json")}
print("built-in no limit price",sum(g([c.get(p.name,p) for p in w]))/len(w))
