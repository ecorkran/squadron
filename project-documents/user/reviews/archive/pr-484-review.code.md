---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: squadron
  number: 484
  url: https://github.com/ecorkran/squadron/pull/484
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: FAIL
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/484
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261231
dateUpdated: 20261231
reviewedSha: 9c027875f3edde5b9a97b4143a966927705d0e45
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/src/squadron/review/coverage.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/src/squadron/review/saved_pr_review.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/src/squadron/review/postable_review.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/src/squadron/review/review_client.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/src/squadron/review/models.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/src/squadron/cli/commands/review_pr_judge.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/src/squadron/recipes/recipe_merge.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/src/squadron/recipes/recipe_runner.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/src/squadron/recipes/pr_judge.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/src/squadron/review/git_utils.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/src/squadron/review/config_only.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/src/squadron/cli/commands/review_pr.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/src/squadron/review/diff_files.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/src/squadron/review/rounds/gating_scope.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/src/squadron/pipeline/actions/review_round_finish.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/src/squadron/cli/commands/review.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/src/squadron/review/command_review/run.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/src/squadron/pipeline/actions/review_rounds.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/src/squadron/review/persistence.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/docs/COMMANDS.md"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/src/squadron/pipeline/actions/review.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/src/squadron/review/section_coverage.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/CHANGELOG.md"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/src/squadron/recipes/kept_findings.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/src/squadron/data/recipes/haiku-line-pass-verified.yaml"
searches:
  - "grep impose_(diff|output)_coverage|coverage_findings|\\.coverage\\b|COVERAGE_CATEGORY in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/src"
  - "grep split_by_category|merge_recipe|change_input|drop_findings|apply_sort|PostableReview\\(|postable_json_fields|review_complete in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/src"
  - "grep def changed_paths|def template_for_config_only|def size_diff|class SizedDiff|def describe_cut_files|diff_exclude_patterns in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/src/squadron"
  - "grep structured_findings|def merged_verdict in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/src/squadron"
  - "grep \\.verdict\\s*=|replace\\([^)]*verdict=|verdict_from_findings\\(|merged_verdict(_from_severities)?\\( in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/src/squadron"
  - "list_files src/squadron/review/rounds/*.py in ."
  - "grep gating_scope|move_outside|limit_to_change|finish_later_round|impose_section_coverage in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/src/squadron"
  - "grep from_result|review_pr_from|json_fields in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/src/squadron/cli"
  - "grep coverage|keep_categories|verifiers|combs in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/src/squadron/data/recipes"
  - "grep review-coverage|review coverage|[Cc]overage finding|cut off at the output|made no successful tool in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb"
  - "grep raw_category in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/src/squadron/recipes/recipe_outcome.py"
  - "grep 0\\.26\\.1|^## \\[|Unreleased in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/CHANGELOG.md"
  - "grep coverage_findings|apply_gating_scope|apply_code_diff_scope|finish_later_round in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/tests"
  - "grep def map_historical_category in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/src/squadron"
  - "grep structured_findings|coverage in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/src/squadron/pipeline/actions/review.py"
  - "grep split_by_category|COVERAGE|review-coverage|scored\\b|scored = in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/src/squadron/benchmark/recall"
  - "grep coverage in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/tests/pipeline/actions/test_review_round_finish.py"
  - "grep haiku-line-pass in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-dbbcb7fb/src/squadron/review/default_reviewer.py"
turns: 46
promptTokens: 1066763
cachedTokens: 937544
cacheWriteTokens: 129197
completionTokens: 18365
durationSeconds: 114.0
costUsd: 0.796202
squadronVersion: 0.26.17
findings:
  - id: F001
    severity: fail
    category: correctness
    summary: "The changed-lines filter and later rounds still turn an under-read review into PASS"
    location: "src/squadron/review/coverage.py:101-103"
  - id: F002
    severity: concern
    category: correctness
    summary: "A PASS with both coverage gaps records a false \"model's own verdict\""
    location: "src/squadron/review/coverage.py:136-139"
  - id: F003
    severity: note
    category: consistency-rot
    summary: "Making the coverage finding gating also sends it to combs, verifiers and benchmark scoring"
    location: "src/squadron/recipes/kept_findings.py:69"
  - id: F004
    severity: note
    category: error-handling-observability
    summary: "`_hidden_files` can leave files out without naming them"
    location: "src/squadron/cli/commands/review_pr_judge.py:223"
---

# Review: code — PR #484

**Verdict:** FAIL
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 4 findings | $0.7962 |

## Findings

### [FAIL] The changed-lines filter and later rounds still turn an under-read review into PASS

For a CONCERNS or FAIL review, `_impose` now stores the finding only in `coverage_findings`. Two places recompute the verdict from `result.findings` alone and never read that field:

- **`src/squadron/review/rounds/gating_scope.py:125-138`:** `_rederive_verdict` calls `merged_verdict(result.findings, complete)`.
  - It runs for every `sq review code --diff` and `sq review pr`, through `apply_code_diff_scope` (`src/squadron/cli/commands/review.py:1172`, and the recipe route in `review_recipe.py`).
  - It also runs in pipelines, through `apply_scope_to_result`.
- **`src/squadron/pipeline/actions/review_round_finish.py:114`:** `_apply_composition` does the same for later rounds, including after `_without_repeats` removes findings.

**Failure case:**
1. The reviewer reads too little and says CONCERNS.
2. All its concerns are on pre-existing lines, so they move to `outside_change`.
3. The verdict is re-derived as PASS, while `coverage_findings` stays non-empty.
4. `PostableReview.from_result` posts PASS. `--judge` does not rescue it: with nothing to judge, `apply_sort` returns the review unchanged.

This is the defect #478 describes. It also contradicts `CHANGELOG.md:19` ("can no longer end as PASS once its findings are set aside") and the PR body's "would otherwise become PASS".

**Fix:**
- Put the rule "PASS plus held coverage findings means add them and make it CONCERNS" in one helper. Call it after every verdict re-derivation.
- `recipe_merge.py:305-309` and `saved_pr_review.py:208-216` already write this rule twice.
- On a recipe result, the helper must also add a `finding_reviewers` entry for each added finding. `pipeline/actions/review.py:1156` zips the two with `strict=True`.
- Add tests for both paths. Neither has a test with `coverage_findings` set.

Reviewer: sonnet-high

### [CONCERN] A PASS with both coverage gaps records a false "model's own verdict"

`review_client.py:432-434` calls `impose_diff_coverage` and then `impose_output_coverage`. Take a PASS that has both an unread diff and an exhausted output budget:

1. The first call adds its finding and changes the verdict to CONCERNS.
2. The second call formats its description from the changed verdict: "The model's own verdict was CONCERNS". The model said PASS.
3. `_impose` treats the review as one that never passed, so the output finding goes to `coverage_findings`, not `findings`. This contradicts the comment at `models.py:358-360`.

The false sentence gets posted if the first finding is later dropped with `--drop`, because `_settled` then promotes the second one.

**Fix:** capture the model's own verdict before either check runs, and add both findings to `findings` when that verdict was PASS. Add a test with both gaps on a PASS; the new test covers only CONCERNS and FAIL.

Reviewer: sonnet-high

### [NOTE] Making the coverage finding gating also sends it to combs, verifiers and benchmark scoring

Under `keep_categories`, the finding used to be filtered out before these steps. Now:

- **Combs and verifiers:** they receive it and can drop or dispute it. `pr_judge.py:63` withholds it from the judge because reading the code cannot disprove it, and the same reason applies here. The PR body says no shipped default uses a comb or verifier. The shipped `haiku-line-pass-verified` recipe does have verifiers. Excluding `COVERAGE_CATEGORY` in `comb_input` and `verifiable`, while still counting it as gating, would close this.
- **Benchmark scoring:** `benchmark/recall/scoring.py:186` and `real_work.py:72` use the same function. Coverage findings now count in their gating numbers for filtered recipes, so those numbers may not compare with earlier reports.

Reviewer: sonnet-high

### [NOTE] `_hidden_files` can leave files out without naming them

`changed_paths(...) or []` turns a failed git call into "nothing is hidden", while `patterns` still removes those files from the diff. The judge would then not know they changed. The docstring says both lists are empty when git cannot answer, which is true only for the first call. Returning `[], []` on `None` would send the unfiltered diff instead.

Reviewer: sonnet-high

### Run Digest

- Response length: 4517 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 46
- Tokens — prompt / cached / cache write / completion / reasoning: 1066763 / 937544 / 129197 / 18365 / not computed
- Duration: 114.0 s
- Cost: $0.80
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
