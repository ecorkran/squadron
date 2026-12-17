"""Label ten-case findings against the known bugs, blind: label_ten_cases.py LABEL [LABEL ...] (2026-12-17).

One tool-less Sonnet 5.5 call per case through the Agent SDK. Every CONCERN and FAIL finding of the named labels' three
runs goes in one shuffled pile with no label or run shown. Writes ten-cases-labels-<LABEL>-blind.json for each label, in
the shape ten_case_hits.py reads. Run it with squadron's python. A model's labels, not a person's.
"""
import asyncio, json, pathlib, random, re, sys
from claude_agent_sdk import AssistantMessage, ClaudeAgentOptions, TextBlock, query
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
LABELS = sys.argv[1:] or sys.exit(__doc__)
cases = json.load(open(HERE / "ten-cases.json"))
PROMPT = """Below are the known bugs of one code change and a list of code review findings on that change.
For each finding give one label:
- a bug id: the finding names that bug's file and symbol (or the same defect in the same function) and says what is wrong in the same way. The location alone is not enough.
- adjacent: a different defect in the same function as a known bug.
- not-a-hit: anything else, whether or not the finding is true.
Reply with only a JSON array, one object per finding in order: {"n": <number>, "label": "...", "reason": "<one short sentence>"}.
"""
def findings(name):
    for label in LABELS:
        for run in (1, 2, 3):
            review = json.loads((HERE / "out" / f"{name}-{label}-{run}.json").read_text())
            for f in review["findings"] + review.get("outside_change", []):
                if str(f.get("severity", "")).upper() in ("CONCERN", "FAIL"):
                    text = re.sub(r"\n*Reviewers?:[^\n]*\s*$", "", f["description"])
                    yield {"case": name, "run": run, "title": f["title"], "of": label}, f"{f['title']}\nat {f.get('location')}\n{text}"
async def label_case(name):
    pile = list(findings(name)); random.Random(20261217).shuffle(pile)
    case = (HERE.parents[1] / "review-recall-cases" / f"{name}.yaml").read_text()
    bugs = re.findall(r"^- id: (\S+)", case, re.M)
    known = case[re.search(r"^bugs:", case, re.M).start():].split("\nsource:")[0].split("\nnotes:")[0]
    body = PROMPT + "\n# Known bugs\n" + known + "\n\n# Findings\n" + "\n\n".join(f"## {i}\n{t}" for i, (_, t) in enumerate(pile, 1))
    for attempt in range(3):
        text = ""
        async for m in query(prompt=body, options=ClaudeAgentOptions(model="claude-sonnet-5-5", tools=[], setting_sources=[], max_turns=1)):
            if isinstance(m, AssistantMessage):
                text += "".join(b.text for b in m.content if isinstance(b, TextBlock))
        try:
            got = {e["n"]: e for e in json.loads(text[text.index("["):text.rindex("]") + 1])}
            if set(got) == set(range(1, len(pile) + 1)) and all(e["label"] in (*bugs, "adjacent", "not-a-hit") and e["reason"].strip() for e in got.values()):
                print("labelled", name, len(pile), flush=True)
                return [{**k, "disputed": False, "label": got[i]["label"], "reason": got[i]["reason"]} for i, (k, _) in enumerate(pile, 1)]
        except (ValueError, KeyError, TypeError) as exc:
            print("retry", name, exc, flush=True)
    sys.exit(f"{name}: no complete labelling in three attempts")
async def main():
    gate = asyncio.Semaphore(3)
    async def one(name):
        async with gate:
            return await label_case(name)
    rows = [r for part in await asyncio.gather(*(one(n) for n in cases)) for r in part]
    for label in LABELS:
        mine = [{k: v for k, v in r.items() if k != "of"} for r in rows if r["of"] == label]
        (HERE / f"ten-cases-labels-{label}-blind.json").write_text(json.dumps(mine, indent=1))
asyncio.run(main())
