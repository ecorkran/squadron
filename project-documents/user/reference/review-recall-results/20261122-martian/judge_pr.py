"""Judge stored reviews with the shipped PR judge (slice 389, D10): judge_pr.py ALIAS LABEL RUN[,RUN] [JOBS] [CASE].

It measured 389's judge (KEEP or DROP) and no longer runs: slice 390 replaced that judge. It stays because triage_pr.py and
sort_set.py import its helpers.

Each case of cases.json is read from out/<name>-lp-new-<run>.json and judged by `squadron.recipes.pr_judge.judge_review`,
with the sandbox at head as the worktree and as the conventions root. Writes comb/<LABEL>/<name>-lp-new-<run>.json in
comb.py's shape, so convert.py reads it as a comb's. `kept` is every index of `findings` that would be posted: KEEP,
UNDECIDED and the findings not sent. A case with an output is skipped, so a killed or failed run is started again.

Run from the squadron checkout with the provider key exported: `set -a; . ./.env; set +a; uv run python <this file> ...`.
"""
import asyncio
import json
import pathlib
import subprocess
import sys
from functools import partial

from squadron.core.file_write import write_new_file
from squadron.recipes.comb_call import StageModel
from squadron.recipes.model_ref import unusable_alias_reason
from squadron.recipes.pr_judge import judge_review, judged_findings
from squadron.recipes.stage_config import stage_model
from squadron.review.models import StructuredFinding, Verdict
from squadron.review.postable_review import PostableReview
from squadron.review.review_client import run_review_with_profile

HERE = pathlib.Path(__file__).resolve().parent
REVIEWER = "lp-new"


def git(sandbox: str, *args: str) -> str:
    return subprocess.run(["git", "-C", sandbox, *args], check=True, capture_output=True, text=True).stdout.strip()


def postable(source: pathlib.Path, sha: str) -> PostableReview:
    """The stored review as the post step would hold it. Its structured findings have no description; `findings` does."""
    stored = json.loads(source.read_text())
    described, structured = stored["findings"], stored["structured_findings"]
    if [f["title"] for f in described] != [f["summary"] for f in structured]:
        sys.exit(f"{source.name}: findings and structured_findings differ in length or titles")
    findings = [
        StructuredFinding(
            id=item["id"],
            severity=item["severity"],
            category=item["category"],
            summary=item["summary"],
            description=full["description"],
            location=item["location"],
            location_verified=item["location_verified"],
            raw_category=item["raw_category"],
            conflicts_with=item["conflicts_with"],
        )
        for item, full in zip(structured, described, strict=True)
    ]
    return PostableReview(
        reviewed_sha=sha,
        model=stored["model"],
        verdict=Verdict(stored["verdict"]),
        findings=findings,
        total_findings=len(findings),
        complete=True,  # the harness scores findings, not the verdict
    )


async def judge_one(case: dict[str, str], source: pathlib.Path, target: pathlib.Path, model: StageModel, sem: asyncio.Semaphore) -> None:
    sandbox = case["sandbox"]
    async with sem:
        sha = await asyncio.to_thread(git, sandbox, "rev-parse", "HEAD")
        changed = await asyncio.to_thread(git, sandbox, "diff", "--name-only", case["base_local"], "HEAD")
        review = await asyncio.to_thread(postable, source, sha)
        judgement = await judge_review(
            review,
            worktree=pathlib.Path(sandbox),
            changed_paths=changed.splitlines(),
            model=model,
            review_call=partial(run_review_with_profile, convention_root=sandbox, setting_sources_override=[]),
        )
    index_of = {finding.id: index for index, finding in enumerate(review.findings)}
    refs = {f"F{n}": index_of[finding.id] for n, finding in enumerate(judged_findings(review), 1)}
    decisions = {
        ref: [judgement.decisions[review.findings[index].id].verdict.value, judgement.decisions[review.findings[index].id].reason or ""]
        for ref, index in refs.items()
    }
    dropped = set(judgement.dropped_ids)
    kept = [index for index, finding in enumerate(review.findings) if finding.id not in dropped]
    output = {
        "case": case["name"],
        "reviewer": REVIEWER,
        "comb": model.alias,
        "model": model.model,
        "refs": refs,
        "decisions": {ref: decision for ref, decision in decisions.items() if decision[0] != "UNDECIDED"},
        "unjudged": [ref for ref, decision in decisions.items() if decision[0] == "UNDECIDED"],
        "kept": kept,
        # No finding to send means no call: nothing was spent. Otherwise what the provider reported, or null.
        "cost_usd": judgement.cost.cost_usd if refs else 0.0,
    }
    write_new_file(target, json.dumps(output, indent=1).encode(), force=True)
    print(f"{source.name}: sent {len(refs)}, dropped {len(dropped)}, undecided {len(output['unjudged'])}", flush=True)


async def main() -> int:
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    alias, label, runs = sys.argv[1], sys.argv[2], sys.argv[3].split(",")
    jobs = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    only = sys.argv[5] if len(sys.argv) > 5 else None
    reason = unusable_alias_reason("judge", alias)
    if reason is not None:
        sys.exit(reason)
    model = stage_model(alias)
    cases = [c for c in json.loads((HERE / "cases.json").read_text()).values() if only in (None, c["name"])]
    if not cases:
        sys.exit(f"no case named {only}")
    work = [(case, HERE / "out" / f"{case['name']}-{REVIEWER}-{run}.json") for case in cases for run in runs]
    missing = [source.name for _, source in work if not source.exists()]
    if missing:
        sys.exit(f"missing review files: {', '.join(missing)}")
    folder = HERE / "comb" / label
    folder.mkdir(parents=True, exist_ok=True)
    todo = [(case, source) for case, source in work if not (folder / source.name).exists()]
    sem = asyncio.Semaphore(jobs)
    results = await asyncio.gather(
        *(judge_one(case, source, folder / source.name, model, sem) for case, source in todo), return_exceptions=True
    )
    failed = [(source.name, result) for (_, source), result in zip(todo, results, strict=True) if isinstance(result, BaseException)]
    print(f"judged {len(todo) - len(failed)}, already done {len(work) - len(todo)}, failed {len(failed)}")
    for name, error in failed:
        print(f"  {name}: {error!r}"[:300])
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
