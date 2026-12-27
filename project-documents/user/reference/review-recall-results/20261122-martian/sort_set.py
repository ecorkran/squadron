"""Sort any stored set of reviews with the shipped judge (slice 390, D11): sort_set.py OUT_DIR CASES_JSON REVIEW_PATTERN JOBS [CASE].

REVIEW_PATTERN is the review's path with {name} for the case's name. One `judge_review` call a review, with the default judge, the
diff text the shipped judge sends and the default size limits, whatever this machine's config says. Writes OUT_DIR/<name>.json in
triage_set.py's shape, which e18.py scores. A finding with no answer is written as FIX, which is how squadron treats it, and its
index is in `undecided`. A case with an output is skipped, so a killed or partly failed run is continued by the same command.
"""
import asyncio
import json
import pathlib
import sys
from typing import Any

from judge_pr import git, postable
from squadron.config.keys import CONFIG_KEYS
from squadron.core.file_write import write_new_file
from squadron.recipes.comb_call import StageModel
from squadron.recipes.model_ref import unusable_alias_reason
from squadron.recipes.pr_judge import judge_review
from squadron.recipes.sort_call import change_input
from squadron.recipes.stage_config import stage_model
from squadron.review.default_reviewer import PR_JUDGE_MODEL
from squadron.review.finding_sort import SortAnswer
from squadron.review.models import ReviewResult
from squadron.review.review_client import run_review_with_profile
from squadron.review.templates import ReviewTemplate


def default_limit(key: str) -> int:
    value = CONFIG_KEYS[key].default
    assert isinstance(value, int), key
    return value


class KeepingCall:
    """The shipped review call for one sandbox; keeps the result, whose raw output goes into the file."""

    def __init__(self, sandbox: str) -> None:
        self._sandbox = sandbox
        self.result: ReviewResult | None = None

    async def __call__(self, template: ReviewTemplate, inputs: dict[str, str], **settings: Any) -> ReviewResult:
        self.result = await run_review_with_profile(
            template, inputs, convention_root=self._sandbox, setting_sources_override=[], **settings
        )
        return self.result


async def sort_one(case: dict[str, str], source: pathlib.Path, target: pathlib.Path, model: StageModel, sem: asyncio.Semaphore) -> int:
    """Sort one review and write its file; the number of findings that got no answer."""
    sandbox = case["sandbox"]
    async with sem:
        sha = await asyncio.to_thread(git, sandbox, "rev-parse", "HEAD")
        diff = await asyncio.to_thread(git, sandbox, "diff", case["base_local"], "HEAD")
        review = await asyncio.to_thread(postable, source, sha)
        call = KeepingCall(sandbox)
        judgement = await judge_review(
            review,
            worktree=pathlib.Path(sandbox),
            change=change_input(
                diff,
                max_file_chars=default_limit("review.max_file_size_bytes"),
                max_total_chars=default_limit("review.max_total_injection_bytes"),
            ),
            model=model,
            review_call=call,
        )
    index_of = {finding.id: index for index, finding in enumerate(review.findings)}
    decisions = {index_of[finding_id]: decision for finding_id, decision in judgement.sort.decisions.items()}
    undecided = [index for index, decision in decisions.items() if decision.answer is SortAnswer.UNDECIDED]
    output = {
        "case": case["name"],
        "model": model.model,
        "sent": list(decisions),
        "decisions": {index: [decision.treated_as.value, decision.reason or ""] for index, decision in decisions.items()},
        "undecided": undecided,
        # No finding to send means no call: nothing was spent. Otherwise what the provider reported, or null.
        "cost_usd": judgement.cost.cost_usd if decisions else 0.0,
        "raw_output": call.result.raw_output if call.result else "",
    }
    write_new_file(target, json.dumps(output, indent=1).encode(), force=True)
    print(f"{source.name}: sent {len(decisions)}, undecided {len(undecided)}", flush=True)
    return len(undecided)


async def main() -> int:
    if len(sys.argv) not in (5, 6):
        sys.exit(__doc__)
    out, cases, pattern, jobs = sys.argv[1:5]
    only = sys.argv[5] if len(sys.argv) > 5 else None
    if reason := unusable_alias_reason("judge", PR_JUDGE_MODEL):
        sys.exit(reason)
    folder = pathlib.Path(out)
    folder.mkdir(parents=True, exist_ok=True)
    chosen = [case for case in json.loads(pathlib.Path(cases).read_text()).values() if only in (None, case["name"])]
    if not chosen:
        sys.exit(f"no case named {only}")
    todo = [
        (case, pathlib.Path(pattern.format(name=case["name"])), target)
        for case in chosen
        if not (target := folder / f"{case['name']}.json").exists()
    ]
    sem, model = asyncio.Semaphore(int(jobs)), stage_model(PR_JUDGE_MODEL)
    results = await asyncio.gather(*(sort_one(*item, model, sem) for item in todo), return_exceptions=True)
    failed = [(source.name, r) for (_, source, _), r in zip(todo, results, strict=True) if isinstance(r, BaseException)]
    undecided = sum(r for r in results if isinstance(r, int))
    print(f"sorted {len(todo) - len(failed)}, already done {len(chosen) - len(todo)}, failed {len(failed)}, undecided findings {undecided}")
    for name, error in failed:
        print(f"  {name}: {error!r}"[:300])
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
