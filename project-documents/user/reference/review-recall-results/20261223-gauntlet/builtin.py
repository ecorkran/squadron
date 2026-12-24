"""Run Claude Code's built-in /code-review over the sandboxes: builtin.py WORK_DIR MODEL_ID EFFORT RUN JOBS [PR_LIMIT]; skips reviews that exist.

Uses the installed `claude` on its own login, with no user or project settings, no MCP servers and no memory. Commands run in Claude
Code's sandbox: no reads under the home folder but the pull request's sandbox, and no network. The review runs in a subagent, whose
structured answer is read from its transcript, as Code Gauntlet's own runner does. Writes the files score.py and judge.py read.
"""
import concurrent.futures, json, os, pathlib, subprocess, sys, time, uuid
WORK, MODEL, EFFORT, RUN, JOBS = pathlib.Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5])
LIMIT = int(sys.argv[6]) if len(sys.argv) > 6 else None
FLAGS = os.environ.get("REVIEW_FLAGS", "")  # more /code-review flags, e.g. "--max-findings all"; name the run after them
LABEL = f"builtin-{MODEL}-{EFFORT}-{RUN}"; OUT = WORK / LABEL; OUT.mkdir(exist_ok=True)
HOME = pathlib.Path.home(); PROJECTS = HOME / ".claude" / "projects"
ENV = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_CODE_OAUTH_TOKEN", "ANTHROPIC_API_KEY", "OPENROUTER_API_KEY") and not k.startswith(("CLAUDE_CODE_", "CLAUDECODE"))}
ENV |= {"DISABLE_AUTOUPDATER": "1", "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "GIT_CONFIG_GLOBAL": "/dev/null"}  # git stops at a global config it may not read
FIELDS = {"file": {"type": "string"}, "line": {"type": ["integer", "null"]}, "summary": {"type": "string"}, "failure_scenario": {"type": "string"}}
SCHEMA = {"type": "object", "additionalProperties": False, "required": ["findings"], "properties": {"findings": {"type": "array",
    "description": "Every finding of the review, in the order it ranked them.",
    "items": {"type": "object", "additionalProperties": False, "required": list(FIELDS), "properties": FIELDS}}}}  # Code Gauntlet's schema
def settings(box):
    return json.dumps({"sandbox": {"enabled": True, "failIfUnavailable": True, "allowUnsandboxedCommands": False, "autoAllowBashIfSandboxed": True,
        "filesystem": {"denyRead": [str(HOME)], "allowRead": [box], "denyWrite": [box]}, "network": {"deniedDomains": ["*"]}},
        "permissions": {"blockReadsOutsideWorkingDirectories": True, "blockWritesOutsideWorkingDirectories": True, "deny": ["WebFetch", "WebSearch"]}})
def findings(answer):
    rows = answer.get("findings") if isinstance(answer, dict) else None
    return rows if isinstance(rows, list) and all(isinstance(r, dict) and set(FIELDS) <= set(r) for r in rows) else None
def answers(envelope, session):
    yield envelope.get("structured_output")
    for path in sorted(PROJECTS.glob(f"*/{session}/subagents/**/*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True):
        for line in reversed(path.read_text().splitlines()):
            content = (json.loads(line).get("message") or {}).get("content")
            yield from (b["input"] for b in reversed(content if isinstance(content, list) else []) if isinstance(b, dict) and b.get("name") == "StructuredOutput")
def from_text(text):
    """The findings of a review that answered with a JSON block in its text and not with the structured-output tool."""
    try:
        rows = json.loads(text[text.index("["):text.rindex("]") + 1])
    except ValueError:
        return None
    return findings({"findings": rows})
def one(case):
    out = OUT / f"{case['name']}.json"
    if out.exists():
        return None
    start, session = time.time(), str(uuid.uuid4())
    try:
        p = subprocess.run(["claude", "-p", "--output-format", "json", "--model", MODEL, "--effort", EFFORT, "--session-id", session, "--setting-sources", "", "--strict-mcp-config",
            "--settings", settings(case["sandbox"]), "--permission-mode", "dontAsk", "--allowedTools", "Read,Grep,Glob,Agent,Skill,Bash", "--json-schema", json.dumps(SCHEMA)],
            input=f"/code-review {EFFORT} {FLAGS} {case['base_local']}...HEAD", cwd=case["sandbox"], env=ENV, capture_output=True, text=True, timeout=2400)
    except subprocess.TimeoutExpired:
        return f"TIMEOUT {case['name']}"
    seconds = time.time() - start
    (OUT / f"{case['name']}.log").write_text(p.stdout + p.stderr)
    try:
        envelope = json.loads(p.stdout)
    except ValueError:
        return f"NO OUTPUT {case['name']}: exit {p.returncode} {(p.stdout + p.stderr)[-200:]!r}"
    found = next((f for a in answers(envelope, session) if (f := findings(a)) is not None), None)
    if found is None and not envelope.get("is_error"):
        found = from_text(str(envelope.get("result")))
    if envelope.get("is_error") or found is None:
        return f"NO OUTPUT {case['name']}: {str(envelope.get('result'))[-200:]!r}"
    if any("NOT PERFORMED" in x["summary"].upper() for x in found):
        return f"NOT PERFORMED {case['name']}: {found[0]['summary'][:200]!r}"
    out.write_text(json.dumps({"findings": found, "cost_usd": envelope["total_cost_usd"], "duration_seconds": seconds, "session": session, "models": envelope.get("modelUsage"), "denials": envelope.get("permission_denials")}, indent=1))
    return f"done {case['name']} {seconds:.0f}s ${envelope['total_cost_usd']:.2f} {len(found)} findings, {len(envelope.get('permission_denials') or [])} denied"
cases = dict(list(json.loads((WORK / "cases.json").read_text()).items())[:LIMIT])
with concurrent.futures.ThreadPoolExecutor(JOBS) as pool:
    for line in pool.map(one, cases.values()):
        if line:
            print(line, flush=True)
reviews = cost = 0
with (WORK / f"{LABEL}-comments.jsonl").open("w") as f:
    for url, case in cases.items():
        if (path := OUT / f"{case['name']}.json").exists():
            r = json.loads(path.read_text()); reviews += 1; cost += r["cost_usd"]
            for x in r["findings"]:
                f.write(json.dumps({"pull_request": url, "path": x["file"], "line": x["line"], "text": f"{x['summary']}\n\n{x['failure_scenario']}".strip()}) + "\n")
print(f"{LABEL}: {reviews} of {len(cases)} reviews, ${cost:.2f} list")
