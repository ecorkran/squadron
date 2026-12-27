---
docType: reference
project: squadron
dateCreated: 20261122
dateUpdated: 20261226
status: draft
---

# Squadron code review on Martian's Code Review Bench (2026-11-22)

Squadron's code reviewers run on the 50 public PRs of [Code Review Bench](https://github.com/withmartian/code-review-benchmark) and scored by that harness against its 173 golden comments, beside the 21 tools it already holds.

## Files

- `prs.py`, `prs.json`: base and head commit of each PR, from the GitHub API.
- `setup.py`, `cases.json`: one two-commit sandbox per PR (merge base, then PR head), no history. Sandboxes are scratch and are rebuilt by `setup.py WORK_DIR`; `cases.json` holds their paths.
- `run_review.sh`, `batch.py`: one `sq review code --diff <base>` per case and reviewer; `RUN`, `REVIEW_LABEL`, `REVIEW_RULES` and `REVIEW_NO_TOOLS` select a repeat run or a prompt variant. `run.sh` is the first version, kept because the earliest runs used it. Outputs in `out/`, logs in `logs/`.
- `comb.py`: the code comb of `../20261113-comb/comb.yaml`, one call per review. Decisions in `comb/<comb>/`; `comb/luna-r+opus-high/` is opus-high over what luna-r kept.
- `convert.py`: adds one squadron entry to the harness's `benchmark_data.json`. `judge.sh` runs the harness's extract, dedup and judge steps for that entry with a judge model on OpenRouter.
- `e7.py`, `dedupe/line-pass/`: does plain haiku merge the findings both `haiku-line-pass` reviewers raised (2026-12-08), and its stored replies.
- `e8.py`, `labels/`: do effect, trigger and certainty labels rank findings better than FAIL and agreement (2026-12-08), and the stored replies of haiku, sonnet-high and opus-high.
- `harness-results/`: the harness's result files for the squadron entries, copied from the harness checkout.
- `e11.py`: recall and precision of `haiku-line-pass-verified` on the public set with and without its disputed findings, and the disputed findings that match a golden comment (2026-12-14). Argument: the harness's result directory for the judge model.
- `e12.py`, `ten-cases.json`, `ten-cases-labels.json`: the same recipe on the ten original cases of `../../review-recall-cases/`. The first JSON is the cases file for `run_review.sh`, the second one label per finding (an agent's, not checked by a person).
- `ten_case_hits.py`: hits per run and label on the ten original cases, from a labels file of `ten-cases-labels.json`'s shape, over each review's JSON `findings` plus `outside_change` (the basis `convert.py --outside` gives the public set); `--list` prints the findings to label (slice 954, D9). On the `haiku-line-pass-verified` runs and labels it gives the hit counts of `e12.py`'s "without disputed" view.
- `e13.py`: two templates' recall and precision per run on the public set, and the findings the round rules moved outside the change with those that matched a golden comment (2026-12-15, slice 954). `ten-cases-labels-lp-old.json` and `ten-cases-labels-lp-new.json` are the agent labels for `ten_case_hits.py`.
- `e14.py`: recall, precision and pairwise unions of any judged entries, from an `evaluations.json` (2026-12-16). `harness-results/claude-sonnet-5-5/` holds the entries judged through `judge_sdk_proxy.py`.
- `label_ten_cases.py`: blind hit labels for the ten original cases by Sonnet 5.5, one call per case, into `ten-cases-labels-<label>-blind.json` for `ten_case_hits.py` (2026-12-17).
- `e15.py`: how much the stored reviewers overlap, and the golden comments none of them found (2026-12-17).
- `judge_pr.py`: runs the PR judge (`sq review pr --judge`, slice 389) over the stored `haiku-line-pass` reviews and writes `comb/<label>/`, which `../20261222-models56/judge.sh` scores through `ENTRY=LABEL:RUN@COMB` (2026-12-23).
- `sort_set.py`: runs the shipped finding sort (`sq review pr --judge`, slice 390) over any stored set of reviews, with the default judge and the default size limits; `e18.py` scores its folder (2026-12-26). `judge_pr.py` no longer runs since that slice; its helpers are imported here and in `triage_pr.py`.
- `e16.py`: the judge's dropped and undecided counts and cost per run, and every dropped finding that matched a golden comment. Argument: the harness's `evaluations.json` (2026-12-23).
- `judge_sdk_proxy.py`: a local OpenAI-style endpoint that answers the harness's extract, dedup and judge steps with a Claude model through the Agent SDK, for when OpenRouter credits are short. Run it with squadron's python, with `MARTIAN_API_KEY` set (it answers only requests that send that token), and point `MARTIAN_BASE_URL` at it.
- `recipe_sections.py`: reads the "Disputed" table and the verify rows of a saved Recipe section, for `convert.py`, `e11.py` and `e12.py`.

## Settings

- `run_review.sh` and `batch.py`: `REVIEW_CASES` is the cases file (unset: `cases.json`); `REVIEW_SAVE=1` also writes the review's Recipe section to `out/<case>-<label>-<n>.md`, and a case then needs both files.
- `run_review.sh`: `SQ` is the `sq` to run, an absolute path (unset: the installed one). A recipe with `verifiers` needs a build that knows the key.
- `convert.py --disputed`: also sends each review's "Disputed" rows to the entry.
- `convert.py --outside`: also sends each review's `outside_change` findings, the ones a code review's round rules moved out of the gate, so the entry holds every finding the reviewer raised. Not with a comb.
- `setup.py` skips a case only when its sandbox holds the case's base commit, so an empty sandbox directory is rebuilt.

## Notes

- Reviewers: haiku-xhigh (50 reviews), sol-r (50), sol on the Codex plan (43; stopped to keep the plan's 5-hour window).
- The harness has a model split each tool's comments into separate issues before judging. Squadron findings with full text were split about three ways, so each entry is scored with titles only (`-t`) and, for some, with full text.
- `sq` reads provider keys from the `.env` of its working directory; `run.sh` loads squadron's.
