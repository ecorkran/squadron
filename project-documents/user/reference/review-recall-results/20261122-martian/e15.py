"""How much reviewers overlap, and the bugs nobody found: e15.py (2026-12-17). Reads harness-results/ beside it."""
import json,os,collections
H=os.path.join(os.path.dirname(os.path.abspath(__file__)),"harness-results/")
cases=json.load(open(H+"../cases.json")); ST={"bug","security","concurrency","data","api"}
def load(j):
    ev=json.load(open(H+j+"/evaluations.json")); hit={}; allg={}
    tools={t for u in cases for t in ev.get(u,{})}
    for t in tools:
        if any(t not in ev[u] or ev[u][t].get("errors_count") for u in cases): continue
        s=set()
        for u in cases:
            for g in ev[u][t].get("true_positives",[]):
                if g.get("category") in ST: s.add((u,g["golden_comment"])); allg[(u,g["golden_comment"])]=(g["severity"],g["category"])
            for g in ev[u][t].get("false_negatives",[]):
                if g.get("category") in ST: allg[(u,g["golden_comment"])]=(g["severity"],g["category"])
        hit[t]=s
    return hit,allg
def pair(h,a,b,N):
    A,B=h[a],h[b]; m=N-len(A); g=len(B-A); ind=1-(1-len(A)/N)*(1-len(B)/N)
    print(f"  {a[3:]:18} then {b[3:]:18} {len(A)} {len(B)} union {len(A|B)} ({len(A|B)/N:.1%}) indep {ind:.1%}; second catches {g}/{m}={g/m:.0%} of misses vs {len(B)/N:.0%} overall")
h5,g5=load("claude-sonnet-5-5"); N=len(g5); print("judge5.5",N,sorted(h5))
for a,b in [("sq-ember-lane-t","sq-ember2-lane-t"),("sq-ember-lane-t","sq-ds1214-lane-t"),("sq-ember2-lane-t","sq-ds1214-lane-t"),("sq-ember-lane-t","sq-haikux-lane-t"),("sq-ember2-lane-t","sq-haikux-lane-t"),("sq-ds1214-lane-t","sq-haikux-lane-t"),("sq-lpnew1-t","sq-lpnew2-t"),("sq-lpold1-t","sq-lpold2-t"),("sq-ember-t","sq-ember2-t"),("sq-ember-t","sq-haikux-t"),("sq-ember-t","sq-ds1214-t"),("sq-ember2-t","sq-ds1214-t"),("sq-ds1214-t","sq-haikux-t")]: pair(h5,a,b,N)
h,g=load("anthropic_claude-sonnet-4.5"); n=len(g); print("judge4.5",n,len(h))
for a,b in [("sq-haiku-t","sq-haiku2-t"),("sq-haiku-t","sq-haikuline-t"),("sq-haiku2-t","sq-haikuline-t"),("sq-haiku-t","sq-fable-t"),("sq-haiku2-t","sq-fable-t"),("sq-haiku-t","sq-solr-t"),("sq-haiku2-t","sq-solr-t"),("sq-opus-t","sq-opus2-t"),("sq-sonnet-t","sq-sonnet2-t"),("sq-haiku-t","sq-opus-t")]:
    if a in h and b in h: pair(h,a,b,n)
ext=[t for t in h if not t.startswith("sq")]; sq=[t for t in h if t.startswith("sq")]
single=[t for t in ["sq-haiku-t","sq-haiku2-t","sq-fable-t","sq-solr-t","sq-haikuline-t","sq-opus-t","sq-opus2-t","sq-sonnet-t","sq-sonnet2-t"] if t in h]
print("single sq",{t:len(h[t]) for t in single}); print("external",{t:len(h[t]) for t in ext})
allsq=set().union(*(h[t] for t in sq)); allx=set().union(*(h[t] for t in ext)); a5=set().union(*h5.values())
print("ever: ours4.5",len(allsq),"outside",len(allx),"both",len(allsq|allx),"judge5.5 ours",len(a5),"everything",len(allsq|allx|a5))
P=single+ext; c=collections.Counter(sum(k in h[t] for t in P) for k in g); print("reviewers finding each bug of",len(P),sorted(c.items()))
print("sev by never found:"); nv=set(g)-(allsq|allx|a5)
for k in nv: print("  ",g[k],k[0][19:],k[1][:260].replace("\n"," "))
# greedy curve of single reviewers
cov=set(); left=set(single)
while left:
    t=max(sorted(left),key=lambda t:len(h[t]-cov)); cov|=h[t]; left.remove(t); print("greedy",t,len(cov),end=" | ")
print()
for cat in ST:
    ks={k for k in g if g[k][1]==cat}
    print(cat,len(ks),{t[3:]:f"{len(h[t]&ks)/len(ks):.0%}" for t in single},{"ember":f"{len(h5['sq-ember-t']&ks)/len(ks):.0%}","ds":f"{len(h5['sq-ds1214-t']&ks)/len(ks):.0%}"})
for sev in ["Critical","High","Medium","Low"]:
    ks={k for k in g if g[k][0]==sev}; print(sev,len(ks),"found by ours",len(ks&(allsq|a5)),"anyone",len(ks&(allsq|a5|allx)))
low=[k for k in g if 1<=sum(k in h[t] for t in P)<=3]; print("hard (1-3 of",len(P),"):",len(low),collections.Counter(g[k][0] for k in low))
