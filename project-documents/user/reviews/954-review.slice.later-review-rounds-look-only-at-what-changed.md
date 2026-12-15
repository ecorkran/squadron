---
docType: review
layer: project
reviewType: slice
slice: later-review-rounds-look-only-at-what-changed
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261214
dateUpdated: 20261214
reviewedSha: 11bb7b6426a1760e2d7c2d0f41bac35b69a4b5de
reviewedBlob: bdffedc028e2373b173e6e71661699d4a13f9ff3
reviewedBlobCurrent: false
parentBlob: 61118b2e28e8778c66be6c715c8aa295c100afd9
parentBlobCurrent: true
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 94
injected:
  - key: input
    path: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md"
    chars: 40199
    sha256: 360705f256aa2fcb6752d98daf58bfbc29ee94ca389145dabfd4047b5356dcb2
    whole: true
  - key: against
    path: "project-documents/user/architecture/900-arch.maintenance-and-refactoring.md"
    chars: 2090
    sha256: c5b8ecf451d99b9ec36789cc49909c7e9bfc246f12e1d7b97ba9a3d605d2609c
    whole: true
filesRead:
  - "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "src/squadron/data/pipelines/P6.yaml"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/pipeline/actions/review_recipe.py"
  - "src/squadron/pipeline/actions/review_outputs.py"
  - "src/squadron/pipeline/models.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/pipeline/actions/dispatch.py"
  - "src/squadron/pipeline/actions/review_outcomes.py"
  - "src/squadron/metrology/review_outcome_models.py"
  - "src/squadron/review/models.py"
  - "src/squadron/review/parsers.py"
  - "src/squadron/review/addressed/screens.py"
  - "src/squadron/pipeline/actions/findings_addressed/judge.py"
  - "src/squadron/review/addressed/judge.py"
  - "src/squadron/review/addressed/models.py"
  - "src/squadron/pipeline/actions/findings_addressed/screens.py"
  - "src/squadron/review/addressed/verification.py"
  - "src/squadron/review/git_utils.py"
  - "src/squadron/data/templates/code.yaml"
  - "src/squadron/review/builders/code.py"
  - "src/squadron/review/persistence.py"
  - "src/squadron/pipeline/state.py"
  - "src/squadron/cli/commands/review.py"
  - "src/squadron/pipeline/steps/review.py"
  - "src/squadron/pipeline/steps/phase.py"
  - "tests/pipeline/actions/test_review_action_single_file.py"
  - "tests/pipeline/test_review_revise.py"
  - "src/squadron/data/pipelines/P456.yaml"
  - "src/squadron/data/pipelines/P56.yaml"
  - "src/squadron/recipes/recipe_merge.py"
  - "project-documents/user/reference/review-recall-results/20261122-martian/run_review.sh"
searches:
  - "grep (?m)^.*\\b47\\b.*$ in project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep round_scope|review_range_end|carried_from|outside_change|OutsideReason|earlier_findings|apply_gating_scope|resolve_round|compute_changed_lines|table_cells|review/rounds in ."
  - "grep def (resolve_slice_diff_range|run_git|location_path|location_span|compute_diff_since|screen_byte_identical|verify_outcomes|screen_exact_match|judge_residue|latest_review|_cell|_table|verdict_from_findings|run_review_with_profile|_findings_block|expand|_validate_findings_addressed_gates|diff_touches|\u2026 in ."
  - "grep round_scope|review_range_end|carried_from|outside_change|OutsideReason|apply_gating_scope|resolve_round|table_cells in /Users/manta/source/repos/manta/squadron"
  - "grep ^4[5-9]\\. \\[.\\] \\*\\*\\( in project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep round_scope|review_range_end|carried|outside_change|OutsideReason|table_cells|earlier_findings in /Users/manta/source/repos/manta/squadron/tests/metrology/test_audit_delta.py"
  - "grep ^\\s*def (resolve_slice_diff_range|run_git|location_path|location_span|compute_diff_since|screen_byte_identical|verify_outcomes|screen_exact_match|judge_residue|latest_review|_cell|_table|verdict_from_findings|run_review_with_profile|_findings_block|expand|_validate_findings_addressed_gates|diff_touc\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep findings-addressed|round_scope|on_not_converging|type: review|review: in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep (async )?def (judge_residue|run_review_with_profile|_review|record_answers|open_outcomes|_save_part|verify_outcomes|compute_diff_since|screen_byte_identical|_run_judge|_run_verifier)\\b|^class ReviewStepType|GATE\\s*=|^\\s+(GATE|REVIEW)\\b|call_timeout_s in /Users/manta/source/repos/manta/squadron/src"
  - "grep async def run_recipe_part|save\\(|to_action_result\\(|verdict in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review_recipe.py"
  - "grep def fold_review_parts|metadata|findings in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review_parts.py"
  - "grep prior_outputs|latest_review|metadata\\[\\\"template\\\"\\]|\\\"template\\\":|TEMPLATE_KEY|metadata\\[TEMPLATE in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def numbered|def finding_label|def outcome_instruction in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def _outcome_finding|def _answerable_of|def _save_or_delete|def _record_id|record_id|def _recipe_part|reviewers in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review_outcomes.py"
  - "grep F\\{|f\"F|F%0|\\\"id\\\"|'id'|finding_id|def _finding_id|\\.id\\b in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep location_verified in /Users/manta/source/repos/manta/squadron/src"
  - "grep structured_findings in /Users/manta/source/repos/manta/squadron/src"
  - "grep _check_locations|check_finding_locations|def parse_review_output|def _verify_location|cwd=|cwd:|verify_locations|_check_cited in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep parse_review_output\\(|cwd_for_checks|cwd=cwd_for_checks|if cwd is not None|_check_cited_paths\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep call_timeout|REVIEW_CALL_TIMEOUT_KEY|ProviderTimeoutError|async def run_review_with_profile|wait_for in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep def _diff_block|def _inject_diff|diff_block|DIFF_BLOCK|\"diff\"\\)|inputs\\.get\\(\"diff\"\\)|inputs\\[\"diff\"\\]|build_diff|_git_diff|def _diff in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep NO_GATING_FINDINGS_LINE|No gating findings|No specific findings|see the Recipe section|not_gating in /Users/manta/source/repos/manta/squadron"
  - "grep conflicts-with|conflicts_with in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep findings|metadata|def load_prior_outputs|def _action_result|ActionResult\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep @review_app\\.command|@app\\.command|def review_code|def code\\(|def _code|--max|--commit|--json|max_revisions|dirty|uncommitted|working tree|def _display_terminal|def _save_part|def _review_once|def _run_loop|def review_slice_loop in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep def run_review_revise|P6|round_scope|def build_review_revise|def _loop_definition|loop body|\"review\": \\{|template: kind|def review_revise_definition in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep template_hash|def .*hash\\(|template_sha|content_hash|sha256 in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep from squadron\\.recipes\\.recipe_merge import|recipe_merge\\._(cell|table)|_cell\\b|_table\\b in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def template_behavior_hash|def builtin_template_hash in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep builtin_template_hash|template_behavior_hash|template_content_hash in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \"conflicts_with\": |\"raw_category\": |\"location_verified\": |\"verdict_source\"|keys\\(\\)\\)\\s*==|set\\(payload\\)|to_dict\\(\\)\\.keys|== \\{\"verdict\" in /Users/manta/source/repos/manta/squadron/tests"
  - "grep review-model\\}|known_keys|\"pr\", \"files\"|optional\\]|\\[\"cwd\", \"files\"|template: code, model in /Users/manta/source/repos/manta/squadron/tests"
  - "grep assert .*(==|config)|def test_ in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_review_revise.py"
  - "grep VerdictSource\\.(DERIVED|STATED|IMPOSED)|verdict_source|verdictSource in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def validate_max_options|dirty|uncommitted|porcelain in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_revise.py"
  - "grep def validate_max_options in /Users/manta/source/repos/manta/squadron/src"
  - "grep def fold_review_parts in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def require_capture|class UsageCapture|def record_from_review|def stamp\\(|def totals|def run_total|cost_cap|max_cost|def record\\(|def records|_records\\[|\\.append\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep def require_capture|def record_from_review|def stamp in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep USAGE_KEY\\b in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files project-documents/user/reference/review-recall-results/{20261122-martian/*,ANSWERS.yaml} in ."
  - "grep \\bSQ\\b|--max-cost|def main|outcomes in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian"
  - "grep argparse|add_argument|def main|findings|outside|json\\.load|\\\"findings\\\"|'findings' in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/convert.py"
  - "list_files project-documents/user/reference/review-recall-results/20261122-martian/out/*-haiku-line-pass-[0-9].json in ."
  - "grep haiku-line-pass|REVIEW_LABEL|run_review.sh|outside|precision|recall in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/README.md"
  - "list_files src/squadron/cli/commands/{review_recipe.py,review_revise.py,stats*.py} in ."
  - "grep def _display_terminal|def _run_review_command|apply_|No specific findings in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep max.cost in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep await save\\(|async def run_recipe_review|save: SaveReview|save\\(merged|\\bsave\\(result\\) in /Users/manta/source/repos/manta/squadron/src/squadron/recipes"
sectionsInDocument: 39
sectionsCovered: 39
effort: xhigh
turns: 95
promptTokens: 13666618
cachedTokens: 13345822
cacheWriteTokens: 320654
completionTokens: 189452
durationSeconds: 890.9
costUsd: 1.27061
costBasis: provider
runId: run-20261215-p4-99ed27f3
squadronVersion: 0.25.14
findings:
  - id: F001
    severity: fail
    category: correctness
    summary: "A round with no reviewer call has no metadata the outcome record needs"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:208"
  - id: F002
    severity: fail
    category: integration
    summary: "Recipe later rounds: the open check and composition must run inside the recipe's save"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:157"
  - id: F003
    severity: fail
    category: verification
    summary: "The D9 measurement can silently reuse the old template's outputs"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/run_review.sh:16-17"
  - id: F004
    severity: concern
    category: correctness
    summary: "A later round that cannot resolve its earlier range end falls back to a whole-diff review and drops open findings"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:181"
  - id: F005
    severity: concern
    category: integration
    summary: "Carried findings have no source for the description D7 requires"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:251"
  - id: F006
    severity: concern
    category: cost-control
    summary: "The judge's spend has no slot on the review's result, so the cost cap may not count it"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:230"
  - id: F007
    severity: concern
    category: error-handling
    summary: "The judge's failure path logs at ERROR under a catch-all, not the WARNING the design tests"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:244"
  - id: F008
    severity: concern
    category: test-impact
    summary: "`carried_from` on `StructuredFinding` changes every finding dict and breaks an exact-equality test"
    location: "tests/pipeline/actions/test_review_action_single_file.py:122-136"
  - id: F009
    severity: concern
    category: correctness
    summary: "`compute_diff_since` takes include pathspecs; D6 asks for paths that exclude the reviews directory"
    location: "src/squadron/review/addressed/screens.py:99"
  - id: F010
    severity: concern
    category: error-handling
    summary: "The round's `git diff --name-only` has no failure handling"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:203"
  - id: F011
    severity: concern
    category: verification
    summary: "Walkthrough step 3 expects the round's range in the reviewer's prompt, which D5 removes"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:382"
  - id: F012
    severity: concern
    category: scope
    summary: "D3 says plan baseline (b) holds, but D1 and D2 change the first review's gating"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:173-174"
    conflictsWith: "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - id: F013
    severity: concern
    category: integration
    summary: "`carried-from` is read from the model's text, and no consumer of the parsed-back file is named"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:104"
  - id: F014
    severity: concern
    category: proportionality
    summary: "Proportionality: the design is heavy for a maintenance slice"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:63"
  - id: F015
    severity: note
    category: data-integrity
    summary: "D9's paragraph re-identifies every stored `code` stage and judge record"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:272"
  - id: F016
    severity: note
    category: dependency
    summary: "Moving `_cell` and `_table` also needs their constants"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:101"
  - id: F017
    severity: note
    category: dependency
    summary: "Plan entry 47's dependency list omits 955"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:10"
  - id: F018
    severity: note
    category: scope
    summary: "\"Review models and recipes\" is narrowed to two specific exclusions"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:68-69"
  - id: F019
    severity: note
    category: structure
    summary: "Files the design touches already exceed the ~300-line guideline"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:103"
  - id: F020
    severity: note
    category: verification
    summary: "D9 depends on sandboxes that exist only on this machine, with no stated outcome if they are absent"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:82"
  - id: F021
    severity: note
    category: clarity
    summary: "Field naming is inconsistent between D5 and D7"
    location: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md:130"
---

# Review: slice — slice 954

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] A round with no reviewer call has no metadata the outcome record needs

D5 step 6 says the no-reviewer round "carries the review file path like any other". D8 requires every review's CONCERN and FAIL findings to be recorded, so this round goes through `open_outcomes`. That path reads `result.metadata["template"]` and `Verdict(result.verdict)` (`src/squadron/pipeline/actions/review_outcomes.py:270-271`). It catches only `MetrologyIdentityError`, `MetrologyStoreError` and `OSError` (`review_outcomes.py:56, 78`). A carried finding in such a round therefore raises `KeyError` inside `_folded` (`src/squadron/pipeline/actions/review.py:404-414`), and the step fails. Test case line 417 expects success and a saved file. The design should say the no-reviewer result carries the template, verdict and model keys that other review results carry, and that it passes through `_folded`.

### [FAIL] Recipe later rounds: the open check and composition must run inside the recipe's save

P6's review-model is the recipe `haiku-line-pass` (`src/squadron/data/pipelines/P6.yaml:8-14`), so the recipe path is the main path for the loop. In that path, `run_recipe_review` calls the step's `save` callback before it returns (`src/squadron/pipeline/actions/review_recipe.py:170-172, 184`). The recipe record is written in the same function, around that save (`src/squadron/recipes/recipe_review.py:224-232`). D2 puts `apply_gating_scope` at the start of `save` (line 157). D5 orders the open check (step 4), composition (step 5) and save (step 6), and never says where the recipe path runs them. If they run after `run_recipe_part` returns, the review file and recipe record show the verdict and findings from before carried findings were added. The design should say that `resolve_round` runs before the recipe runs, and that `finish_later_round` runs inside `save`, before `_save_part`.

### [FAIL] The D9 measurement can silently reuse the old template's outputs

`run_review.sh` exits before calling `sq` when `out/<case>-<label>-<n>.json` already exists (`have_output && exit 0`). The default label is the alias, `haiku-line-pass`. `out/` already holds `<case>-haiku-line-pass-1.json` and `-2.json` for the public cases, which are the file names D9's two runs would produce. Lines 281-282 name the builds and run counts, but not a `REVIEW_LABEL` per template and run. Run as written, the new template's runs would be skipped and scored from the old template's outputs. The spread would then look like real variation between identical numbers. The implementation must give each template and run its own label, and check that the label has no stale output before scoring. This does not change the run counts the ruling keeps.

### [CONCERN] A later round that cannot resolve its earlier range end falls back to a whole-diff review and drops open findings

When the earlier review has no stamp or its sha no longer resolves, D4 runs the review "as a first review". The verdict is then computed only from the new whole-diff review. Earlier CONCERN and FAIL findings that are still open drop out of the verdict and out of the reviser's feedback, so the loop can pass. That is fail-open, against plan baseline (c) and the design's own "Open is the fail-closed direction" (line 246). Tests 414 and 421 accept it with a WARNING. The design should fail the step, or keep the earlier findings open in the verdict, when the round cannot be measured.

### [CONCERN] Carried findings have no source for the description D7 requires

D7 says carried findings keep their "original severity, category, location, title and description". An earlier finding's `ActionResult.findings` entry is `StructuredFinding.__dict__` (`src/squadron/pipeline/actions/review.py:926`). That has `summary` and no `description` (`src/squadron/review/models.py:70-86`), while `ReviewFinding.description` is required (`models.py:88-94`). The dict also holds a lowercase severity (`models.py:534`), but `verdict_from_findings` takes `list[ReviewFinding]` with the uppercase `Severity` enum (`src/squadron/review/parsers.py:150`). D5 step 5 and the writer both need `ReviewFinding` objects. The design should name where the description comes from (add it to the carried dict, or read the earlier file) and how a dict becomes a `ReviewFinding`.

### [CONCERN] The judge's spend has no slot on the review's result, so the cost cap may not count it

D6 says the judge's spend "is captured under the review action and counts toward the run's totals and cost cap". The executor adds one record per action result: `services.spend.add(result.metadata.get(USAGE_KEY))` (`src/squadron/pipeline/executor.py:1297`). `stamp` writes one `USAGE_KEY` and overwrites any previous one (`src/squadron/pipeline/usage_capture.py:304-307`). The review action stamps only its reviewer's record (`src/squadron/pipeline/actions/review.py:675`). A judge record would need to be merged in, or stored under another key that the spend reader sums. The design should say which, and test that the cap sees the judge's spend.

### [CONCERN] The judge's failure path logs at ERROR under a catch-all, not the WARNING the design tests

D6 (line 244) and tests 420 and 426 say a judge timeout or provider error logs a WARNING. The shared transport catches every `Exception`, logs with `logger.exception` (ERROR, with traceback), and returns `failed=True` (`src/squadron/review/addressed/judge.py:117-132`). The timeout is `ProviderTimeoutError` (`src/squadron/review/turn_capture.py:205`). A catch-all that neither re-raises nor names a type falls outside the project's exception rule. The design should name the exception types the judge handles and the log level. It should either change the catch-all or state why it stays.

### [CONCERN] `carried_from` on `StructuredFinding` changes every finding dict and breaks an exact-equality test

Finding dicts are `sf.__dict__` (`src/squadron/pipeline/actions/review.py:926`), so the new field adds a key to every finding. The test at lines 122-136 asserts exact equality against the current keys (`id`, `severity`, `category`, `summary`, `location`, `location_verified`, `raw_category`, `conflicts_with`). It breaks as soon as `StructuredFinding.carried_from` exists (design line 102). The design does not say the key is written only when set, and does not name this test as one to update. The file's own comment at lines 130-131 shows the project's usual handling for a new key.

### [CONCERN] `compute_diff_since` takes include pathspecs; D6 asks for paths that exclude the reviews directory

D6 step 1 (line 223) says `compute_diff_since(<earlier end>)` runs "with `paths` that exclude the reviews directory". The code builds `path_args = ["--", *paths]` (`screens.py:99`), which includes only the given paths. Passed the reviews directory as written, the diff would hold only the reviews directory. The earlier review's own file makes that non-empty on every later round, so no round would read as unchanged, and test 417 ("no judge call") fails. The design should use the exclude form `:(exclude)<dir>`, which `git_utils._changed_paths` already uses with `:!` (`src/squadron/review/git_utils.py:560`), and test it.

### [CONCERN] The round's `git diff --name-only` has no failure handling

D1, D3, D5 step 6 and D6 step 1 each name a git failure outcome. D5 step 1 does not. `_changed_paths` returns `None` on git failure (`src/squadron/review/git_utils.py:551-564`), and a first review turns that into `EmptyScopeError` (`git_utils.py:585-593`). A later round needs a stated outcome, most likely the same failure as a first review. Otherwise an implementer may read a failure as "no reviewable file", skip a round that has real changes, and say nothing.

### [CONCERN] Walkthrough step 3 expects the round's range in the reviewer's prompt, which D5 removes

Step 3 says the reviewer's prompt "names a diff range between two shas". D5 (lines 210-216) replaces the sentence that names the range, and test 412 requires "no `git diff` command" in a round prompt. The builder prints the range only in its first-round branch (`src/squadron/review/builders/code.py:86-98`). The range is in the recorded inputs (integration requirement, line 361). Step 3 should check the recorded inputs, or the prompt should name the range.

### [CONCERN] D3 says plan baseline (b) holds, but D1 and D2 change the first review's gating

Plan entry 47 baseline (b) reads "the first round is unchanged: the whole diff, every finding" (plan line 522). D3 applies D1 and D2 to first reviews, both under `round_scope: changes` and in `sq review code` generally. So a first review's out-of-change findings stop setting the verdict and stop reaching the reviser. D3 keeps the prompt and the file the same, but first-round gating does change. Plan item (1) requires that out-of-change findings not gate, so the plan's own items conflict for first rounds unless (b) means the prompt. The design should state which reading it takes, and list the first-round verdict change as a deliberate deviation.

### [CONCERN] `carried-from` is read from the model's text, and no consumer of the parsed-back file is named

The parser reads `conflicts-with:` from the model's raw text (`src/squadron/review/parsers.py:119, 874-878`). If `carried-from:` is read the same way, the reviewer can write it. The value would reach `carried_from`, the outcome record's `carried` flag (D8) and the carried counts. Carried status is squadron's own fact, so it should come from the reviser's data, not from text the model wrote. Test 431 ("saved later-round file parsed back") names no consumer. D7 uses `carried_from` on the in-memory dict, and nothing in the design reads a saved review file back for findings. The design should name that consumer, or drop the parse-back.

### [CONCERN] Proportionality: the design is heavy for a maintenance slice

The architecture asks maintenance slices to use the standard process "but lighter-weight given the maintenance nature" (`900-arch.maintenance-and-refactoring.md:41`). This design has ten decisions, an 18-row component table, two new packages, a new config key, a new report table, a new review-file section, a judge parameterisation and a 260-review measurement. Cuts that keep the plan's measure intact:
- The "Carried findings" stats table (D8, line 263). Keep the `carried` flag and the filter, so existing tables don't double-count. The plan does not name a new report.
- Technical Scope (lines 55-72) restates the plan entry's four changes and the component table. Keep the exclusions and cut the rest.
- Data Flow (lines 119-121) restates D1 to D7's ordering. Cut it.

### [NOTE] D9's paragraph re-identifies every stored `code` stage and judge record

`template_behavior_hash` covers `system_prompt` (`src/squadron/metrology/identity.py:316-326`). The CLI already notes that changing the code template "would re-identify every stored stage" (`src/squadron/cli/commands/review.py:120-122`). Once the paragraph ships, the baselines from 953 D8 and 437 no longer match the shipped `code` template. D9's Recorded section should say so, so later comparisons use the right identity.

### [NOTE] Moving `_cell` and `_table` also needs their constants

`_cell` uses `_ESCAPED_CELL_CHARS` and `_NO_VALUE` (`src/squadron/recipes/recipe_merge.py:186-191`). Line 101 does not list them as moving. Without them the helper cannot run, and copying them would duplicate logic.

### [NOTE] Plan entry 47's dependency list omits 955

Plan line 522 lists "[305, 437, 952]". The design also needs 955, which the plan's 955 entry says 954 is judged on. That is not a conflict, since the design adds a dependency. The Project Manager should know the plan's list is incomplete. The plan was not edited.

### [NOTE] "Review models and recipes" is narrowed to two specific exclusions

Plan entry 47 excludes "review models and recipes" (plan line 522). The design narrows that to "no recipe definition and no review-model default changes". D2 does change recipe review output (`RecipeReviewInfo`, `finding_reviewers`). The narrowing is needed for the recipe path the loop uses, but the design should say so, since the plan's wording is broader.

### [NOTE] Files the design touches already exceed the ~300-line guideline

`src/squadron/pipeline/actions/review.py` (over 950 lines), `src/squadron/cli/commands/review.py` (over 1600) and `src/squadron/review/persistence.py` (over 840) are all past the guideline. The design adds writers and calls to each (D2, D7, D8). The new writers should go in new modules, as `review/rounds/` does, rather than in `persistence.py`.

### [NOTE] D9 depends on sandboxes that exist only on this machine, with no stated outcome if they are absent

Success criterion line 348 requires D9's section, and line 284 decides whether the paragraph ships. If the sandboxes are missing, the design does not say whether the slice completes without the paragraph. One sentence would settle it.

### [NOTE] Field naming is inconsistent between D5 and D7

State Management calls the carried round `first_round` on the finding dict. D7 and the component table call the field `carried_from`. Use one name.

### Run Digest

- Response length: 38231 chars
- Response is newline-free: no
- Tool calls made: 94
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 95
- Tokens — prompt / cached / cache write / completion / reasoning: 13666618 / 13345822 / 320654 / 189452 / not computed
- Duration: 890.9 s
- Cost: $1.27 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 21
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 21
- Finding-shaped matches — surviving validation: 21
