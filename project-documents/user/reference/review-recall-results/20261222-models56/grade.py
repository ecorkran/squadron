"""Grade the piles: grade.py PILE_DIR MODEL SUFFIX JOBS. One tool-less call per case; writes hitsSUFFIX.json, skips finished cases.
The brief is ../20261122-reading/grade/BRIEF.md, as for the earlier grades. A reply that misses a flaw or a review, or names a
finding that does not exist, is asked for again (three tries), never repaired."""
import asyncio, json, pathlib, re, sys
from claude_agent_sdk import AssistantMessage, ClaudeAgentOptions, ResultMessage, TextBlock, query
HERE = pathlib.Path(__file__).resolve().parent
piles, model, suffix, jobs = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3], int(sys.argv[4])
brief = (HERE.parent / "20261122-reading/grade/BRIEF.md").read_text()
SYSTEM = brief + "\n\nThe files are in the message. You have no tools: reply with the content of hits.json only, as one JSON object."
def check(text, flaws, reviews):
    got = json.loads(re.search(r"\{.*\}", text, re.S).group(0))
    assert sorted(f["id"] for f in got["flaws"]) == sorted(f["id"] for f in flaws), "flaw ids"
    for f in got["flaws"]:
        assert set(f["hits"]) == set(reviews), "review ids"
        for rid, idx in f["hits"].items(): assert set(idx) <= reviews[rid], f"finding index {rid}"
    return got
async def one(pile, sem):
    out = pile / f"hits{suffix}.json"
    if out.exists(): return 0.0
    files = [pile / "flaws.json", *sorted(pile.glob("r[0-9][0-9].json"))]
    flaws = json.loads(files[0].read_text())["flaws"]
    reviews = {p.stem: {f["i"] for f in json.loads(p.read_text())["findings"]} for p in files[1:]}
    prompt = "\n\n".join(f"=== {p.name} ===\n{p.read_text()}" for p in files); cost = 0.0
    async with sem:
        for attempt in range(3):
            text = []
            try:
                async for m in query(prompt=prompt, options=ClaudeAgentOptions(model=model, effort="high", system_prompt=SYSTEM, tools=[], setting_sources=[], max_turns=1)):
                    if isinstance(m, AssistantMessage): text += [b.text for b in m.content if isinstance(b, TextBlock)]
                    elif isinstance(m, ResultMessage): cost += m.total_cost_usd or 0
                out.write_text(json.dumps(check("".join(text), flaws, reviews), indent=1)); print("graded", pile.name, flush=True); return cost
            except Exception as err: print("retry", pile.name, attempt, repr(err)[:200], flush=True)
    print("NOT GRADED", pile.name, flush=True); return cost
async def main():
    sem = asyncio.Semaphore(jobs)
    print("cost $%.2f" % sum(await asyncio.gather(*(one(p, sem) for p in sorted(piles.iterdir()) if p.is_dir()))))
asyncio.run(main())
