"""Does asking "how bad is it" rank findings better than FAIL/CONCERN?  e8.py MODEL_ALIAS [--ask]

Run from the repository root with `uv run python`. Takes haiku-line-pass's 267 merged findings (e7.py's groups), and for each PR
sends the diff and that PR's findings to one model, with no tools and an empty working directory. The model is not shown the FAIL or
CONCERN label, which reviewer raised a finding, or that two did. Replies are kept in labels/MODEL_ALIAS/; --ask makes missing calls.

The score was fixed before any reply was read: effect 3 (security, data, crash, wrong_result), 1 (degraded), 0 (maintainability,
none); trigger 2 / 1 / 0; certainty 2 / 1 / 0; introduced by the change 1. "with agreement and FAIL" adds 2 and 1.
The bar is the rule "FAIL or both reviewers" at the same number of findings. Ties are broken at random, averaged over 400 orders.
"""
import asyncio, contextlib, difflib, io, json, pathlib, random, re, runpy, subprocess, sys, tempfile
from squadron.models.aliases import model_effort, resolve_model_alias

HERE = pathlib.Path(__file__).resolve().parent; alias = sys.argv[1]; LABELS = HERE / "labels" / alias
ask = "--ask" in sys.argv; sys.argv = sys.argv[:1]
with contextlib.redirect_stdout(io.StringIO()): e7 = runpy.run_path(str(HERE / "e7.py"))
ENTRY = e7["ENTRY"]; STRICT = {"bug", "security", "concurrency", "data", "api"}; SEVERE = {"Critical", "High"}
EFFECT = {"security": 3, "data": 3, "crash": 3, "wrong_result": 3, "degraded": 1, "maintainability": 0, "none": 0}
TRIGGER = {"normal": 2, "edge": 1, "rare": 0}; CERTAINTY = {"certain": 2, "likely": 1, "speculative": 0}; INTRODUCED = {"yes": 1, "no": 0}
SYSTEM = "You assess code review findings. You have everything you need in the prompt. Do not use tools. Answer with one JSON object and nothing else."
PROMPT = """Below are a code change and the findings reviewers wrote about it. Do not look for new problems. For each finding, check its claim against the change and answer four questions.

effect: what happens to a user, operator or caller when the problem occurs?
  security: someone gets access, data or control they should not have
  data: data is lost, corrupted or stored wrong
  crash: an error, exception, hang, failed build or failed request
  wrong_result: the feature does the wrong thing, or does nothing
  degraded: slower, noisier or harder to operate, but the result is right
  maintainability: nothing happens at run time; naming, duplication, comments, tests, style
  none: the claim is wrong, or nothing happens
trigger: when does it happen?
  normal: in ordinary use of the changed code
  edge: with an input, state or configuration that real users will reach sometimes
  rare: only with unusual timing, a misuse, or several unlikely things together
certainty: does the change shown prove the claim?
  certain: you can point at the lines that prove it
  likely: the lines fit the claim, but it depends on code you cannot see
  speculative: it is a guess, or the lines shown do not support it
introduced: did this change cause it? yes or no (no: it was already there)

Answer with JSON only, one entry for every finding:
{"findings": {"1": {"effect": "crash", "trigger": "edge", "certainty": "likely", "introduced": "yes"}}}

## The change

%s

## The findings

%s
"""


def prs():
    for url, name, labeled in e7["work"]:
        by = {i.label: i.finding for i in labeled}; groups = ()
        if name in e7["replies"]:
            with contextlib.suppress(e7["DedupeReplyError"]): groups = e7["parse_groups"](e7["replies"][name], {i.label: i.member for i in labeled})
        grouped = {l for g in groups for l in g}; items = [tuple(g) for g in groups] + [(l,) for l in by if l not in grouped]
        random.Random(name).shuffle(items)  # the merged ones must not come first
        yield url, name, by, items


def prompt_for(url, by, items):
    case = e7["cases"][url]; diff = subprocess.run(["git", "-C", case["sandbox"], "diff", f"{case['base_local']}...HEAD"], capture_output=True, text=True, errors="replace", check=True).stdout
    # One write-up per finding: the merged ones would otherwise be recognizable by their length.
    return PROMPT % (diff, "\n".join(f"{n}. {by[g[0]].title}\n  location: {by[g[0]].location}\n  {' '.join(by[g[0]].description.split())}\n" for n, g in enumerate(items, 1)))


async def label_all(work):
    from claude_agent_sdk import ClaudeAgentOptions, ResultMessage, query
    model, _ = resolve_model_alias(alias); effort = model_effort(alias); gate = asyncio.Semaphore(4); empty = tempfile.mkdtemp()
    async def one(url, name, by, items):
        path = LABELS / f"{name}.json"
        if path.exists() or not items: return
        options = ClaudeAgentOptions(model=model, system_prompt=SYSTEM, tools=[], allowed_tools=[], setting_sources=[], cwd=empty, extra_args={"strict-mcp-config": None}, **({"effort": str(effort)} if effort else {}))
        async with gate:
            async for m in query(prompt=prompt_for(url, by, items), options=options):
                if isinstance(m, ResultMessage):
                    if m.is_error: print(f"FAILED {name}: {m.result}"); return
                    path.write_text(json.dumps({"reply": m.result, "cost_usd": m.total_cost_usd}, indent=1))
    LABELS.mkdir(parents=True, exist_ok=True); await asyncio.gather(*(one(*w) for w in work))


work = list(prs())
if ask: asyncio.run(label_all(work))
rows, cost, missing = [], 0.0, 0
for url, name, by, items in work:
    if not items: continue
    stored = json.load(open(LABELS / f"{name}.json")); cost += stored["cost_usd"] or 0
    answers = json.loads(re.search(r"\{.*\}", stored["reply"], re.DOTALL).group(0))["findings"]
    titles = [c["text"] for c in e7["cands"][url].get(ENTRY, [])]; group_of = {k: n for n, m in enumerate(e7["dedup"][url].get(ENTRY) or []) for k in m}
    cluster = lambda k: group_of.get(k, ("solo", k))
    at = {l: cluster(max(range(len(titles)), key=lambda k: difflib.SequenceMatcher(None, f.title.lower(), titles[k].lower()).ratio())) for l, f in by.items()}
    gold = [(cluster(titles.index(x["matched_candidate"])), n, x) for n, x in enumerate(e7["evals"][url][ENTRY]["true_positives"]) if x["matched_candidate"] in titles]
    for number, g in enumerate(items, 1):
        a = answers.get(str(number)); missing += a is None; a = a or {}
        hits = [(url, n, x) for c, n, x in gold if c in {at[l] for l in g}]
        rows.append({"answers": a, "fail": any(str(by[l].severity) == "FAIL" for l in g), "both": len(g) > 1, "real": bool(hits), "title": by[g[0]].title,
                     "bugs": {(u, n) for u, n, x in hits if x.get("category") in STRICT}, "severe": {(u, n) for u, n, x in hits if x.get("category") in STRICT and x["severity"] in SEVERE},
                     "score": EFFECT.get(a.get("effect"), 0) + TRIGGER.get(a.get("trigger"), 0) + CERTAINTY.get(a.get("certainty"), 0) + INTRODUCED.get(a.get("introduced"), 0)})


def caught(chosen): return len(set().union(*(r["bugs"] for r in chosen))), len(set().union(*(r["severe"] for r in chosen))), sum(r["real"] for r in chosen)
def top(key, size, orders=400):
    total = [0, 0, 0]
    for seed in range(orders):
        shuffled = rows[:]; random.Random(seed).shuffle(shuffled); shuffled.sort(key=key, reverse=True)
        total = [t + v for t, v in zip(total, caught(shuffled[:size]))]
    return [t / orders for t in total]
def auc(key, good):
    yes, no = [key(r) for r in rows if good(r)], [key(r) for r in rows if not good(r)]
    return sum((y > n) + (y == n) / 2 for y in yes for n in no) / (len(yes) * len(no))


if __name__ == "__main__":
    print(f"{alias}: {len(rows)} findings, {missing} unanswered, ${cost:.2f}")
    bar = [r for r in rows if r["fail"] or r["both"]]
    print(f"all findings                  bugs, severe, real: {caught(rows)}\nFAIL or both reviewers ({len(bar)})   bugs, severe, real: {caught(bar)}")
    keys = {"random order": lambda r: 0, "FAIL, then CONCERN": lambda r: r["fail"], "agreement and FAIL (2, 1)": lambda r: 2 * r["both"] + r["fail"],
            "labels": lambda r: r["score"], "labels with agreement and FAIL": lambda r: r["score"] + 2 * r["both"] + r["fail"]}
    print(f"\n{'ranked by':32}{'AUC real':>9}{'AUC severe':>11}" + "".join(f"{f'top {s}: bugs/severe/real':>28}" for s in (50, len(bar), 134)))
    for k, key in keys.items(): print(f"{k:32}{auc(key, lambda r: r['real']):>9.2f}{auc(key, lambda r: bool(r['severe'])):>11.2f}" + "".join(f"{'/'.join(f'{v:.0f}' for v in top(key, s)):>28}" for s in (50, len(bar), 134)))
    for field, table in (("effect", EFFECT), ("trigger", TRIGGER), ("certainty", CERTAINTY), ("introduced", INTRODUCED)):
        print(f"\n{field}")
        for value in table:
            v = [r for r in rows if r["answers"].get(field) == value]
            if v: print(f"  {value:16}{len(v):4} findings, {sum(r['real'] for r in v) / len(v):4.0%} real, {sum(bool(r['severe']) for r in v) / len(v):4.0%} severe")
