"""Trial of a three-way judge on stored reviews: triage_pr.py ALIAS LABEL RUN TEMPLATE [JOBS] [CASE].

Reads the reviews judge_pr.py reads, sends the findings the shipped judge would send, with the diff and TEMPLATE (triage.yaml or triage4.yaml, beside this file),
and writes comb/<LABEL>/<name>-lp-new-<run>.json: `decisions` maps a review finding's index to [verdict, reason].
A case with an output is skipped. Run from the squadron checkout with `uv run python <this file> ...`.
"""
import asyncio
import json
import pathlib
import re
import sys

from judge_pr import HERE, REVIEWER, git, postable
from squadron.core.file_write import write_new_file
from squadron.recipes.comb_call import COMB_ALLOWED_TOOLS, StageModel, finding_id_at, render_findings
from squadron.recipes.model_ref import unusable_alias_reason
from squadron.recipes.pr_judge import judged_findings
from squadron.recipes.recipe_outcome import recall_findings_from_structured
from squadron.recipes.stage_config import stage_model
from squadron.review.review_client import run_review_with_profile
from squadron.review.templates import load_template

LINE = re.compile(r"^\W*(F\d+)\b\W*?\b(BLOCK|FIX|MENTION|SKIP|DROP)\b[\s*:—–-]*(.*)$", re.MULTILINE)


async def triage_one(case: dict[str, str], source: pathlib.Path, target: pathlib.Path, model: StageModel, template: str, sem: asyncio.Semaphore) -> None:
    sandbox = case["sandbox"]
    async with sem:
        sha = await asyncio.to_thread(git, sandbox, "rev-parse", "HEAD")
        diff = await asyncio.to_thread(git, sandbox, "diff", case["base_local"], "HEAD")
        review = await asyncio.to_thread(postable, source, sha)
        sent = judged_findings(review)
        output = {"case": case["name"], "model": model.model, "sent": [], "decisions": {}, "cost_usd": 0.0, "raw_output": ""}
        if sent:
            result = await run_review_with_profile(
                load_template(HERE / template),
                {"findings": render_findings(list(recall_findings_from_structured(sent))), "change": diff, "cwd": sandbox},
                profile=model.profile,
                model=model.model,
                allowed_tools=list(COMB_ALLOWED_TOOLS),
                model_allows_tools=model.allows_tools,
                effort=model.effort,
                alias=model.alias,
                max_output_tokens=model.max_output_tokens,
                convention_root=sandbox,
                setting_sources_override=[],
            )
            index_of = {finding.id: index for index, finding in enumerate(review.findings)}
            refs = {finding_id_at(n): index_of[finding.id] for n, finding in enumerate(sent)}
            output["sent"] = list(refs.values())
            output["decisions"] = {refs[ref]: [verdict, reason.strip()] for ref, verdict, reason in LINE.findall(result.raw_output) if ref in refs}
            output["cost_usd"] = result.run_cost.cost_usd
            output["raw_output"] = result.raw_output
            if not output["decisions"]:
                raise RuntimeError(f"no decision line: {result.raw_output[:200]!r}")
    write_new_file(target, json.dumps(output, indent=1).encode(), force=True)
    print(f"{source.name}: sent {len(sent)}, decided {len(output['decisions'])}", flush=True)


async def main() -> int:
    if len(sys.argv) < 5:
        sys.exit(__doc__)
    alias, label, run, template = sys.argv[1:5]
    jobs = int(sys.argv[5]) if len(sys.argv) > 5 else 3
    only = sys.argv[6] if len(sys.argv) > 6 else None
    if reason := unusable_alias_reason("judge", alias):
        sys.exit(reason)
    model = stage_model(alias)
    folder = HERE / "comb" / label
    folder.mkdir(parents=True, exist_ok=True)
    work = [
        (case, source, folder / source.name)
        for case in json.loads((HERE / "cases.json").read_text()).values()
        if only in (None, case["name"])
        for source in [HERE / "out" / f"{case['name']}-{REVIEWER}-{run}.json"]
        if not (folder / source.name).exists()
    ]
    sem = asyncio.Semaphore(jobs)
    results = await asyncio.gather(*(triage_one(*item, model, template, sem) for item in work), return_exceptions=True)
    failed = [(source.name, r) for (_, source, _), r in zip(work, results, strict=True) if isinstance(r, BaseException)]
    print(f"triaged {len(work) - len(failed)}, failed {len(failed)}")
    for name, error in failed:
        print(f"  {name}: {error!r}"[:300])
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
