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
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/484
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261231
dateUpdated: 20261231
reviewedSha: 9948ed0474ab37c83f43a1d25c021d4cfcdab4ec
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src/squadron/review/coverage.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src/squadron/cli/commands/review_pr_judge.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src/squadron/review/saved_pr_review.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src/squadron/recipes/recipe_merge.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src/squadron/review/review_client.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src/squadron/review/rounds/gating_scope.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src/squadron/pipeline/actions/review_round_finish.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src/squadron/review/git_utils.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src/squadron/review/config_only.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src/squadron/review/diff_files.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src/squadron/cli/commands/review_pr.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src/squadron/pipeline/actions/review_fold.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src/squadron/recipes/pr_judge.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src/squadron/cli/commands/review_pr_from.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src/squadron/review/pr_comment.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src/squadron/recipes/recipe_outcome.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src/squadron/review/section_coverage.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src/squadron/review/models.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src/squadron/pipeline/actions/review.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src/squadron/pipeline/actions/review_open_check.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src/squadron/review/rounds/earlier.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/docs/COMMANDS.md"
searches:
  - "grep coverage_findings|impose_diff_coverage|impose_output_coverage|hold_from_pass|change_input|merged_verdict\\(|merged_verdict_from|verdict_from_findings|postable_json_fields|review_complete in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src"
  - "grep \\.verdict\\b|structured_findings|\\.findings\\b|def to_dict|def from_dict|asdict in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src"
  - "grep diff_exclude_patterns|def changed_paths|def template_for_config_only|def size_diff|def describe_cut_files in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src/squadron"
  - "grep apply_judgement|run_judge|drop_findings|PostableReview\\b|\\.total_findings|review\\.coverage|\\.sort\\b in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src/squadron"
  - "grep \\.findings\\b|structured_findings|outcome_from|ReviewResult\\( in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src/squadron/pipeline"
  - "grep _stage_tool_calls|coverage|COVERAGE|raw_category in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src/squadron/recipes"
  - "grep diff\\.noprefix|diff\\.context|DIFF_FORMAT_FLAGS|--unified|-U0 in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src/squadron"
  - "grep VerdictSource\\.IMPOSED|verdict_source\\s*=|def impose_section_coverage in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src/squadron"
  - "grep def structured_findings in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src/squadron/review/models.py"
  - "grep run_review_with_profile|output_budget_exhausted|diff_injection in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src/squadron"
  - "grep merge_recipe|apply_code_diff_scope|apply_gating_scope|impose_ in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src/squadron"
  - "grep load_all_templates|def get_template\\b in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src/squadron/review/templates/__init__.py"
  - "grep coverage_findings|--judge|--drop|review\\.max_total_injection_bytes|cannot pass|could not pass in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347"
  - "grep def map_historical_category in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src/squadron"
  - "grep repeats|def compose|def carried_finding in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src/squadron"
  - "grep def screen_exact_match in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src/squadron"
  - "grep review.coverage|review-coverage in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src/squadron/metrology/review_category_map.py"
  - "grep coverage|cannot pass|read too little|too little in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/docs/COMMANDS.md"
  - "grep def match_key|def concern_plus|def records_from_dicts in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src/squadron/review/addressed"
  - "grep interHunk|inter-hunk in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/tests"
  - "grep undercovered|coverage_findings|read too little in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/tests"
  - "grep def run_git\\b in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src/squadron/review/git_utils.py"
  - "grep def treated_as in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-484-53204347/src/squadron/review/finding_sort.py"
turns: 46
promptTokens: 1217795
cachedTokens: 1080153
cacheWriteTokens: 137620
completionTokens: 20841
durationSeconds: 132.2
costUsd: 0.8692
squadronVersion: 0.26.17
findings:
  - id: F001
    severity: concern
    category: consistency-rot
    summary: "Held coverage findings from a repeated reviewer don't name their run"
    location: "src/squadron/recipes/recipe_merge.py:281"
  - id: F002
    severity: note
    category: security-hygiene
    summary: "Hidden file names reach the judge outside the data fence"
    location: "src/squadron/recipes/sort_call.py:66-67"
  - id: F003
    severity: note
    category: error-handling-observability
    summary: "The judge can get the unfiltered diff without saying so"
    location: "src/squadron/cli/commands/review_pr_judge.py:222-223"
  - id: F004
    severity: note
    category: consistency-rot
    summary: "The template name is a new literal although an enum exists"
    location: "src/squadron/cli/commands/review_pr_judge.py:81"
  - id: F005
    severity: pass
    category: correctness
    summary: "Coverage findings survive the verdict recalculations I traced"
    location: "src/squadron/review/coverage.py#hold_from_pass"
---

# Review: code — PR #484

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 6 findings | $0.8692 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | test-debt | CONCERN | tests/recipes/test_kept_findings.py\#test_squadrons_coverage_finding_always_gates | No test takes a real coverage finding through the recipe category filter |

## Findings

### [CONCERN] Held coverage findings from a repeated reviewer don't name their run

`_coverage_findings` marks each finding with `stage.reviewer` only. Every other finding goes through `reviewer_name()`, which adds `, run N` when a reviewer runs more than once, as the module docstring says ("A repeated reviewer's findings name their run").

With `repeat: 2` and both runs under-reading, the result can hold two coverage findings both marked `Reviewer: x`. They can't be told apart, either in `--json` or once posted. The stage already carries `repeat` and `repeat_count` (`_command_lines` uses them), so add the same suffix here.

Reviewer: sonnet-high

### [NOTE] Hidden file names reach the judge outside the data fence

The names of hidden files are chosen by the pull request's author. They are now listed before `_DATA_LINE` and outside the fence, and that line only says the diff below is data. The judge can drop findings, so consider wording the line to cover file names too. `describe_cut_files` already places paths the same way.

Reviewer: sonnet-high

### [NOTE] The judge can get the unfiltered diff without saying so

If either `changed_paths` call fails, `_hidden_files` returns no patterns and logs nothing here. The docstring says the judge's own `git diff` then gives the reason, but that only happens if it fails too. After a one-off failure, the judge gets the hidden files' content, which can push the diff over the total limit again. A WARNING when either result is `None` would make this visible.

Reviewer: sonnet-high

### [NOTE] The template name is a new literal although an enum exists

`_REVIEW_TEMPLATE = "code"` repeats `BuiltinReviewTemplate.CODE`, which `review/rounds/gating_scope.py` already uses for the same comparison. Referencing the enum keeps the value in one place.

Reviewer: sonnet-high

### [PASS] Coverage findings survive the verdict recalculations I traced

- **Recalculation:** `apply_gating_scope`, `_apply_composition`, `merge_recipe` and `_settled` each stop an under-read review from becoming PASS.
- **Later rounds:** coverage findings have no location, so the exact-match repeat screen cannot drop them.
- **Saved files:** older files without `coverage_findings` still load.

Reviewer: sonnet-high

### Run Digest

- Response length: 2833 chars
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
- Tokens — prompt / cached / cache write / completion / reasoning: 1217795 / 1080153 / 137620 / 20841 / not computed
- Duration: 132.2 s
- Cost: $0.87
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
