"""Triage any stored set of reviews: triage_set.py ALIAS OUT_DIR CASES_JSON REVIEW_PATTERN TEMPLATE JOBS [LIMIT].

REVIEW_PATTERN is the review's path with {name} for the case's name. Otherwise as triage_pr.py: one call a review, the findings
the shipped judge would send, OUT_DIR/<name>.json, and a case with an output is skipped.
"""
import asyncio
import json
import pathlib
import sys

from squadron.recipes.stage_config import stage_model
from triage_pr import triage_one


async def main() -> int:
    alias, out, cases, pattern, template, jobs = sys.argv[1:7]
    folder = pathlib.Path(out)
    folder.mkdir(parents=True, exist_ok=True)
    todo = [
        (case, pathlib.Path(pattern.format(name=case["name"])), target)
        for case in list(json.loads(pathlib.Path(cases).read_text()).values())[: int(sys.argv[7]) if len(sys.argv) > 7 else None]
        if not (target := folder / f"{case['name']}.json").exists()
    ]
    sem, model = asyncio.Semaphore(int(jobs)), stage_model(alias)
    results = await asyncio.gather(*(triage_one(*item, model, template, sem) for item in todo), return_exceptions=True)
    failed = [(source.name, r) for (_, source, _), r in zip(todo, results, strict=True) if isinstance(r, BaseException)]
    print(f"triaged {len(todo) - len(failed)}, failed {len(failed)}")
    for name, error in failed:
        print(f"  {name}: {error!r}"[:300])
    return 1 if failed else 0


sys.exit(asyncio.run(main()))
