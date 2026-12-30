"""Match reviews to known bugs on the Claude login, one call per review: judge_batch.py BUGS.json COMMENTS.jsonl OUT.jsonl JOBS [MODEL]

BUGS is {pull request: [bug text]}, COMMENTS one {"pull_request", "text"} per line, with a finding's whole text. The model sees all
bugs and all comments of one review and names, for each bug, the comments that describe it. OUT keeps every answer, so a rerun asks
only what is missing. Run it with squadron's python (it imports claude_agent_sdk).
"""
import asyncio, json, pathlib, sys
from claude_agent_sdk import AssistantMessage, ClaudeAgentOptions, ClaudeSDKError, ResultMessage, TextBlock, query
BUGS, SRC, OUT, JOBS = json.loads(pathlib.Path(sys.argv[1]).read_text()), pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3]), int(sys.argv[4])
MODEL = sys.argv[5] if len(sys.argv) > 5 else "claude-sonnet-5-5"
SYSTEM = "You are a precise code review evaluator. Always respond with valid JSON."
PROMPT = """You are evaluating an AI code review against a list of known bugs.

For each known bug, decide which of the review's comments identify the SAME underlying issue.
- Accept semantic matches: different wording is fine if it is the same problem.
- A comment may cover several bugs. Read its whole text; a bug described in its body counts.
- The same file or a related topic is not enough: the comment must point at the same bug.

KNOWN BUGS
{bugs}

REVIEW COMMENTS
{comments}

Respond with ONLY a JSON object that maps every bug number to the list of matching comment numbers, empty when none match:
{{"B0": [], "B1": [2]}}"""
comments = {}
for line in SRC.read_text().splitlines():
    c = json.loads(line); comments.setdefault(c["pull_request"], []).append(c["text"])
done = {json.loads(l)["url"] for l in OUT.read_text().splitlines()} if OUT.exists() else set()
async def ask(url, gate):
    bugs, texts = BUGS[url], comments.get(url, [])
    prompt = PROMPT.format(bugs="\n\n".join(f"B{i}: {b}" for i, b in enumerate(bugs)), comments="\n\n".join(f"### Comment {i}\n{t}" for i, t in enumerate(texts)))
    error = None
    async with gate:
        for attempt in range(3):
            try:
                reply = []
                async for m in query(prompt=prompt, options=ClaudeAgentOptions(model=MODEL, system_prompt=SYSTEM, tools=[], setting_sources=[], max_turns=1)):
                    if isinstance(m, AssistantMessage):
                        reply += [b.text for b in m.content if isinstance(b, TextBlock)]
                    elif isinstance(m, ResultMessage) and m.is_error:
                        raise RuntimeError(m.result)
                text = "".join(reply); answer = json.JSONDecoder().raw_decode(text[text.index("{"):])[0]
                found = {i: sorted({int(n) for n in answer[f"B{i}"]}) for i in range(len(bugs))}
                if any(n >= len(texts) or n < 0 for v in found.values() for n in v):
                    raise ValueError("a comment number out of range")
                with OUT.open("a") as f:
                    f.write(json.dumps({"url": url, "found": found, "comments": len(texts), "model": MODEL}) + "\n")
                return None
            except (ClaudeSDKError, RuntimeError, ValueError, KeyError, TypeError, OSError) as exc:
                error = f"{type(exc).__name__}: {exc}"; await asyncio.sleep(3 * 2 ** attempt)
    return f"{url}: {error}"
async def main():
    gate = asyncio.Semaphore(JOBS); todo = [u for u in BUGS if u not in done and BUGS[u] and comments.get(u)]
    bad = [r for r in await asyncio.gather(*(ask(u, gate) for u in todo)) if r]
    print(f"{OUT.name}: {len(todo) - len(bad)} judged, {len(done)} stored before, {len(bad)} failed", *bad[:3], sep="\n")
    sys.exit(1 if bad else 0)
asyncio.run(main())
