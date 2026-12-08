"""Does the shipped dedupe prompt merge haiku-line-pass's repeats on code reviews?  e7.py [--ask]

Run from the repository root with `uv run python`. For each stored haiku-line-pass review (out/*-haiku-line-pass-1.json) the two
reviewers' findings go to plain haiku in the shipped `dedupe` template's words, with no tools, exactly as the recipe's dedupe
stage sends them. Replies are kept in dedupe/line-pass/ and reused; --ask makes the missing calls.

Scored against the Martian judge's own grouping of the same titles (harness-results/, entry sq-linepass-lane-t), and against the
golden comments: how often a finding both reviewers raised matches one, next to a finding raised once.
"""
import concurrent.futures, difflib, json, pathlib, re, subprocess, sys, tempfile
from collections import Counter
from itertools import combinations
from squadron.models.aliases import resolve_model_alias
from squadron.recipes.dedupe import DedupeReplyError, DedupeRun, label_findings, parse_groups, render_labeled_findings
from squadron.recipes.recipe_outcome import recall_findings
from squadron.recipes.stage_config import builtin_template
from squadron.review.models import ReviewFinding, Severity

HERE = pathlib.Path(__file__).resolve().parent; REPLIES = HERE / "dedupe" / "line-pass"; ENTRY = "sq-linepass-lane-t"
JUDGE = HERE / "harness-results" / "anthropic_claude-sonnet-4.5"; REVIEWERS = ("haiku-xhigh", "haiku"); MARK = re.compile(r"\s*Reviewer: (\S+)\s*$")
cases = json.load(open(HERE / "cases.json")); template = builtin_template("dedupe"); model, profile = resolve_model_alias("haiku")
evals, dedup, cands = (json.load(open(JUDGE / f"{n}.json")) for n in ("evaluations", "dedup_groups", "candidates"))


def labeled_of(name):
    runs = {r: [] for r in REVIEWERS}
    for f in json.load(open(HERE / "out" / f"{name}-haiku-line-pass-1.json"))["findings"]:
        if f["severity"] not in ("CONCERN", "FAIL"): continue
        who = MARK.search(f["description"]).group(1)
        runs[who].append(ReviewFinding(severity=Severity(f["severity"]), title=f["title"], description=MARK.sub("", f["description"]), category=f["category"], location=f["location"]))
    return label_findings(*(DedupeRun(r, 1, recall_findings(runs[r])) for r in REVIEWERS))


def reply_of(name, labeled):
    path = REPLIES / f"{name}.reply.txt"
    if path.exists(): return path.read_text()
    if "--ask" not in sys.argv: raise SystemExit(f"no reply for {name}; run with --ask")
    with tempfile.NamedTemporaryFile("w", suffix=".txt") as prompt:
        prompt.write(template.prompt_template.format(findings=render_labeled_findings(labeled))); prompt.flush()
        done = subprocess.run(["sq", "_dispatch-run", "--prompt-file", prompt.name, "--model", model, "--profile", profile, "--system-prompt", template.system_prompt], capture_output=True, text=True, timeout=600)
    if done.returncode: raise RuntimeError(f"{name}: {done.stderr[-400:]}")
    REPLIES.mkdir(parents=True, exist_ok=True); path.write_text(done.stdout); return done.stdout


work = [(url, c["name"], labeled_of(c["name"])) for url, c in cases.items()]
asked = [w for w in work if len({i.label[0] for i in w[2]}) == 2]
with concurrent.futures.ThreadPoolExecutor(4) as pool: replies = dict(zip((w[1] for w in asked), pool.map(lambda w: reply_of(w[1], w[2]), asked)))
n = Counter()
for url, name, labeled in work:
    n["reviews"] += 1; n["findings"] += len(labeled); titles = [c["text"] for c in cands[url].get(ENTRY, [])]
    matched = {tp["matched_candidate"] for tp in evals[url][ENTRY]["true_positives"]}
    near = lambda i: max(range(len(titles)), key=lambda k: difflib.SequenceMatcher(None, i.finding.title.lower(), titles[k].lower()).ratio()) if titles else None
    at = {i.label: near(i) for i in labeled}; judge_group = {k: g for g, members in enumerate(dedup[url].get(ENTRY) or []) for k in members}
    groups = ()
    if name in replies:
        n["calls"] += 1
        try: groups = parse_groups(replies[name], {i.label: i.member for i in labeled})
        except DedupeReplyError as exc: n["unusable"] += 1; print(f"UNUSABLE {name}: {exc.reason}")
    title = {i.label: i.finding.title for i in labeled}; ours = {l: g for g, members in enumerate(groups) for l in members}
    for a, b in combinations(title, 2):
        mine = a in ours and ours.get(a) == ours.get(b); judge = judge_group.get(at[a]) is not None and judge_group.get(at[a]) == judge_group.get(at[b])
        n[f"pairs merged by {'both' if mine and judge else 'haiku only' if mine else 'judge only' if judge else 'neither'}"] += 1
        if mine != judge: print(f"{'HAIKU ONLY' if mine else 'JUDGE ONLY'} {name} {a}/{b}\n    {title[a]}\n    {title[b]}")
    # A golden comment names one matched title; a title the judge grouped with it reports the same bug.
    real_groups = {judge_group[k] for k, t in enumerate(titles) if t in matched and k in judge_group}
    real = {l for l in title if at[l] is not None and (titles[at[l]] in matched or judge_group.get(at[l]) in real_groups)}
    for g in groups: n["groups"] += 1; n["groups matching a golden comment"] += any(l in real for l in g); n["removed"] += len(g) - 1
    for l in title:
        if l not in ours: n["raised once"] += 1; n["raised once matching a golden comment"] += l in real
for key, value in n.items(): print(f"{key:44}{value}")
