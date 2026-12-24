"""Match a reviewer's comments to Code Gauntlet's known bugs with their main judge, over OpenRouter.

Usage: judge.py GAUNTLET_REPO COMMENTS.jsonl OUT.jsonl MAX_USD [PR_LIMIT]   (OPENROUTER_API_KEY in the environment)
COMMENTS holds one {"pull_request", "text"} per line. One call per (known bug, comment), with their judge's own prompt,
system message and medium effort, answered by OpenAI only. OUT keeps every reply, so a rerun asks only what is missing.
MAX_USD bounds what OUT has cost in all. Bugs are the 289 of results.json (their style problems are left out).
"""
import concurrent.futures, importlib.util, json, os, pathlib, sys, threading, time, types, urllib.error, urllib.request
REPO, SRC, OUT, CAP = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3]), float(sys.argv[4])
LIMIT = int(sys.argv[5]) if len(sys.argv) > 5 else None
KEY = os.environ["OPENROUTER_API_KEY"]
sys.path.insert(0, str(REPO))
from bench.runner.epochs import load_epoch
for missing, name in (("openai", "AsyncOpenAI"), ("tqdm", "tqdm")):  # step3 imports them; only its prompt is used
    sys.modules.setdefault(missing, types.SimpleNamespace(**{name: None}))
spec = importlib.util.spec_from_file_location("step3", REPO / "bench/vendor/code-review-benchmark/code_review_benchmark/step3_judge_comments.py")
step3 = importlib.util.module_from_spec(spec); sys.modules["step3"] = step3; spec.loader.exec_module(step3)
SYSTEM = "You are a precise code review evaluator. Always respond with valid JSON."
text = {b.bug_id: b.comment for b in load_epoch("aacr-v1").bugs}
prs = json.loads((REPO / "bench/final-test/results.json").read_text())["pull_requests"]
order = json.loads((REPO / "bench/sets/aacr/subsets.json").read_text())["held-out"][:LIMIT]
bugs = {p["url"]: [text[b["id"]] for b in p["bugs"]] for p in prs}
if os.environ.get("BUGS_JSON"):  # another bug set: {pull request: [bug text, ...]}
    bugs = json.loads(pathlib.Path(os.environ["BUGS_JSON"]).read_text()); order = list(bugs)[:LIMIT]
comments = {}
for line in SRC.read_text().splitlines():
    c = json.loads(line); comments.setdefault(c["pull_request"], []).append(c["text"])
done = {}
if OUT.exists():
    for line in OUT.read_text().splitlines():
        r = json.loads(line); done[r["url"], r["bug"], r["comment"]] = r
spent = sum(r["usd"] for r in done.values()); lock = threading.Lock(); stop = threading.Event()
def parse(content):
    content = content.strip()
    if content.startswith("```"):
        content = content.split("```")[1].removeprefix("json").strip()
    return json.loads(content)
def ask(job):
    global spent
    url, bug, n = job
    body = json.dumps({"model": "openai/gpt-6.2-sol", "reasoning": {"effort": "medium"}, "provider": {"only": ["openai"]}, "usage": {"include": True},
        "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": step3.JUDGE_PROMPT.format(golden_comment=bugs[url][bug], candidate=comments[url][n])}]}).encode()
    for attempt in range(5):
        if stop.is_set():
            return "stopped"
        try:
            req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", body, {"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"})
            reply = json.load(urllib.request.urlopen(req, timeout=120)); usd = reply["usage"]["cost"]
            with lock:
                spent += usd
                if spent >= CAP:
                    stop.set()
            verdict = parse(reply["choices"][0]["message"]["content"])
            with lock, OUT.open("a") as f:
                f.write(json.dumps({"url": url, "bug": bug, "comment": n, "match": bool(verdict["match"]), "confidence": verdict.get("confidence"), "model": reply["model"], "usd": usd}) + "\n")
            return "ok"
        except (urllib.error.URLError, TimeoutError, KeyError, ValueError, TypeError) as exc:
            error = f"{type(exc).__name__}: {exc}"; time.sleep(2 ** attempt)
    return error
jobs = [(u, b, n) for u in order for b in range(len(bugs[u])) for n in range(len(comments.get(u, []))) if (u, b, n) not in done]
print(f"{len(jobs)} calls to make, {len(done)} stored, ${spent:.2f} spent before", flush=True)
with concurrent.futures.ThreadPoolExecutor(16) as pool:
    results = list(pool.map(ask, jobs))
bad = [r for r in results if r != "ok"]
print(f"ok {len(results) - len(bad)}, not ok {len(bad)} {sorted(set(bad))[:3]}; ${spent:.2f} spent in all")
sys.exit(1 if bad else 0)
