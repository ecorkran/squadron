"""Does a third, different reviewer's agreement rescue the findings haiku-line-pass raised once?  e9.py [--ask]

Run from the repository root with `uv run python`. Takes haiku-line-pass's 267 merged findings (e8.py's rows) and, per PR and per
third reviewer, sends plain haiku the line-pass findings (A) and that reviewer's stored CONCERN and FAIL findings (B) in the shipped
`dedupe` template's words, with no tools. A line-pass finding grouped with any B finding has that reviewer's vote. The third
reviewers' findings are not judged; only the vote is used. Replies are kept in votes/REVIEWER/; --ask makes the missing calls.

The bar was fixed before any reply was read. The leftovers are the findings that are neither FAIL nor raised by both line-pass
reviewers. A reviewer's vote is worth having when the leftovers it votes for match a golden comment at least half the time
(leftovers match about one time in five) AND hold at least 10 of the leftovers' strict bugs.
"""
import asyncio, contextlib, io, json, pathlib, re, runpy, sys, tempfile
from itertools import combinations
from squadron.models.aliases import resolve_model_alias
from squadron.recipes.stage_config import builtin_template

HERE = pathlib.Path(__file__).resolve().parent; VOTES = HERE / "votes"; ask = "--ask" in sys.argv
THIRD = ("sonnet-high", "opus-high", "fable-high", "sol-r"); KEPT = ("CONCERN", "FAIL"); MIN_REAL_SHARE, MIN_BUGS = 0.5, 10
sys.argv = ["e8.py", "sonnet-high"]  # e8 needs a labeler to load; its labels are not used here
with contextlib.redirect_stdout(io.StringIO()): e8 = runpy.run_path(str(HERE / "e8.py"))
template = builtin_template("dedupe"); caught = e8["caught"]
block = lambda label, f: f"{label} [{f['severity']}] {f['title']}\n  location: {f['location']}\n  {' '.join(f['description'].split())}\n"
# e8 appends one row per item, PR by PR, skipping PRs with no items.
rows = iter(e8["rows"]); prs = [(name, by, items, [next(rows) for _ in items]) for _, name, by, items in e8["work"] if items]


def third_findings(name, reviewer):
    path = HERE / "out" / f"{name}-{reviewer}-1.json"
    return [f for f in json.load(open(path))["findings"] if f["severity"] in KEPT], json.load(open(path)).get("cost_usd") or 0


def prompt_for(by, items, theirs):
    mine = [{"severity": str(by[g[0]].severity), "title": by[g[0]].title, "location": by[g[0]].location, "description": by[g[0]].description} for g in items]
    return template.prompt_template.format(findings="\n".join([block(f"A{n}", f) for n, f in enumerate(mine, 1)] + [block(f"B{n}", f) for n, f in enumerate(theirs, 1)]))


async def ask_all():
    from claude_agent_sdk import ClaudeAgentOptions, ResultMessage, query
    model, _ = resolve_model_alias("haiku"); gate = asyncio.Semaphore(6); empty = tempfile.mkdtemp()
    options = ClaudeAgentOptions(model=model, system_prompt=template.system_prompt, tools=[], allowed_tools=[], setting_sources=[], cwd=empty, extra_args={"strict-mcp-config": None})
    async def one(reviewer, name, by, items):
        path = VOTES / reviewer / f"{name}.json"; theirs, _ = third_findings(name, reviewer)
        if path.exists() or not theirs: return
        async with gate:
            async for m in query(prompt=prompt_for(by, items, theirs), options=options):
                if isinstance(m, ResultMessage):
                    if m.is_error: print(f"FAILED {reviewer} {name}: {m.result}"); return
                    path.write_text(json.dumps({"reply": m.result, "cost_usd": m.total_cost_usd}, indent=1))
    for r in THIRD: (VOTES / r).mkdir(parents=True, exist_ok=True)
    await asyncio.gather(*(one(r, name, by, items) for r in THIRD for name, by, items, _ in prs))


if ask: asyncio.run(ask_all())
match_cost = {r: 0.0 for r in THIRD}; review_cost = {r: 0.0 for r in THIRD}; unusable = {r: 0 for r in THIRD}
for name, by, items, mine in prs:
    for r in THIRD:
        theirs, cost = third_findings(name, r); review_cost[r] += cost
        for row in mine: row.setdefault("votes", set())
        if not theirs: continue
        stored = json.load(open(VOTES / r / f"{name}.json")); match_cost[r] += stored["cost_usd"] or 0
        found = re.search(r"\{.*\}", stored["reply"], re.DOTALL)
        try: groups = json.loads(found.group(0))["groups"]
        except (AttributeError, ValueError, KeyError): unusable[r] += 1; print(f"UNUSABLE {r} {name}"); continue
        for g in groups:
            if any(str(l).startswith("B") for l in g):
                for l in g:
                    if str(l).startswith("A") and str(l)[1:].isdigit() and 0 < int(l[1:]) <= len(mine): mine[int(l[1:]) - 1]["votes"].add(r)

rows = e8["rows"]; bar = [x for x in rows if x["fail"] or x["both"]]; left = [x for x in rows if not (x["fail"] or x["both"])]
show = lambda label, chosen: print(f"{label:44}{len(chosen):5}{sum(x['real'] for x in chosen):6}{(sum(x['real'] for x in chosen) / len(chosen) if chosen else 0):7.0%}{caught(chosen)[0]:6}{caught(chosen)[1]:8}")
print(f"{'':44}{'n':>5}{'real':>6}{'share':>7}{'bugs':>6}{'severe':>8}")
show("all findings", rows); show("FAIL or both line-pass reviewers (the bar)", bar); show("leftovers", left)
print("\nleftovers a third reviewer voted for")
for r in THIRD:
    voted = [x for x in left if r in x["votes"]]; share = sum(x["real"] for x in voted) / len(voted) if voted else 0
    show(f"  {r}", voted); print(f"    {'PASSES' if share >= MIN_REAL_SHARE and caught(voted)[0] >= MIN_BUGS else 'fails'} the bar; review ${review_cost[r] / 50:.2f} a PR, matching ${match_cost[r]:.2f} in all, {unusable[r]} unusable replies")
for a, b in combinations(THIRD, 2): show(f"  {a} and {b}", [x for x in left if {a, b} <= x["votes"]])
for k in (1, 2, 3, 4): show(f"  at least {k} of the 4", [x for x in left if len(x["votes"]) >= k])
print("\nthe bar plus a third reviewer's votes")
for r in THIRD: show(f"  FAIL, both, or {r}", bar + [x for x in left if r in x["votes"]])
print("\nwhat a vote says about findings already in the bar")
for r in THIRD: show(f"  in the bar, voted by {r}", [x for x in bar if r in x["votes"]]); show(f"  in the bar, not voted by {r}", [x for x in bar if r not in x["votes"]])
