---
docType: review
layer: project
reviewType: tasks
slice: later-review-rounds-look-only-at-what-changed
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/tasks/954-tasks.later-review-rounds-look-only-at-what-changed.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261215
dateUpdated: 20261215
reviewedSha: 7b715ff7b0f6668a411ae022af874a2aba229718
reviewedBlob: be59a478804ab05503975dc25008f2a4115087d3
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 111
injected:
  - key: input
    path: "project-documents/user/tasks/954-tasks.later-review-rounds-look-only-at-what-changed.md"
    chars: 39136
    sha256: 3b0d982ae41d396ec269d74bfc5d78bb85910a4d5885bc903e384e616a475adb
    whole: true
  - key: against
    path: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md"
    chars: 42908
    sha256: 286f9e989bb2c9be450e06390e04bdaffd4b97923dbad33877be1f08601bdf7d
    whole: true
filesRead:
  - "src/squadron/data/pipelines/P6.yaml"
  - "src/squadron/data/pipelines/P56.yaml"
  - "src/squadron/data/pipelines/P456.yaml"
  - "src/squadron/review/git_utils.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/recipes/recipe_merge.py"
  - "src/squadron/review/persistence.py"
  - "src/squadron/review/models.py"
  - "src/squadron/review/parsers.py"
  - "src/squadron/review/review_client.py"
  - "src/squadron/review/addressed/screens.py"
  - "src/squadron/review/addressed/models.py"
  - "src/squadron/pipeline/actions/__init__.py"
  - "src/squadron/pipeline/actions/findings_addressed/judge.py"
  - "src/squadron/pipeline/actions/findings_addressed/screens.py"
  - "src/squadron/review/builders/code.py"
  - "src/squadron/data/templates/code.yaml"
  - "tests/cli/test_review_format.py"
  - "tests/review/test_models.py"
  - "src/squadron/cli/commands/review.py"
  - "src/squadron/pipeline/review_revise.py"
  - "src/squadron/pipeline/actions/review_outputs.py"
  - "src/squadron/pipeline/actions/review_outcomes.py"
  - "src/squadron/metrology/review_outcome_models.py"
  - "src/squadron/stats/outcome_report.py"
  - "tests/pipeline/actions/test_review_action_single_file.py"
  - "src/squadron/review/addressed/verification.py"
  - "src/squadron/pipeline/steps/review.py"
  - "src/squadron/pipeline/steps/phase.py"
  - "project-documents/user/reference/review-recall-results/20261122-martian/ten-cases.json"
  - "docs/PIPELINES.md"
  - "src/squadron/core/usage.py"
  - "src/squadron/pipeline/actions/review_recipe.py"
  - "tests/review/test_cli_review.py"
searches:
  - "grep _NO_VALUE|_ESCAPED_CELL_CHARS|def _cell|def _table|merged_verdict|def verdict_from_findings in /Users/manta/source/repos/manta/squadron/src"
  - "grep _changed_paths|def resolve_slice_diff_range|def run_git|def diff_touches|def compute_diff_since|class RoundDiff in /Users/manta/source/repos/manta/squadron"
  - "grep REVIEWS_DIR\\b|def resolve_reviews_dir in /Users/manta/source/repos/manta/squadron/src"
  - "list_files data/pipelines/P*.yaml in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^\\s*(async )?def |^class |reviews_dir=|_enforce_verdict|assert_reviewable_scope|EmptyScopeError|except  in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep class |location_verified|stated_verdict|verdict_source|finding_reviewers|not_gating|stage_section|complete|conflicts|carried|description|summary in /Users/manta/source/repos/manta/squadron/src/squadron/review/models.py"
  - "grep NO_GATING_FINDINGS_LINE|No specific findings|see the Recipe section|listed above|location:|category:|conflicts-with|conflicts_with|## Findings|def save_review_result|def format_review|def _format_finding|not_gating in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep location_verified\\s*=|def .*verif|_check_location|location_verified= in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep verify_location|check_location|_verify_location|def parse_review_output|location_check|cwd= in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep ^def |_check_cited|_verify_cited|cwd: str \\| None|cwd=cwd_for|parse_review_output\\(|_resolve_under\\( in /Users/manta/source/repos/manta/squadron/src/squadron/review/parsers.py"
  - "grep parse_review_output\\(|verify_cited|_mark_locations|cited_locations|check_locations in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^def |^class |^[A-Z_]+ = |^    [a-z_]+: [^=]+$ in /Users/manta/source/repos/manta/squadron/src/squadron/review/addressed/models.py"
  - "grep def read_findings|def records_from_dicts|def concern_plus|def latest_review|def _match_key|def match_key|def screen_exact_match|def judge_residue|def _resolve_model|def _one_line|def one_line|def verify_outcomes|def _outcome_finding|def open_outcomes|def record_answers|def is_open|class ActionType|G\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep call_timeout|REVIEW_CALL_TIMEOUT_KEY|class JudgeLegResult|async def judge_residue_core|failed: |timeout|TimeoutError|def run_review_with_profile in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep git diff|_fence_for|diff_exclude_patterns|def |optional in /Users/manta/source/repos/manta/squadron/src/squadron/review/builders/code.py"
  - "grep optional|inputs:|system|name: |\\bcode\\b in /Users/manta/source/repos/manta/squadron/src/squadron/data/templates/code.yaml"
  - "grep def test_optional_inputs|_changed_paths|NO_GATING_FINDINGS_LINE|No gating findings|No specific findings|test_review_action_single_file|\"location_verified\"|location_verified in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files tests/{pipeline/test_convergence_resume.py,pipeline/test_findings_addressed_e2e.py,pipeline/test_loop_validation.py,pipeline/test_builtin_pipelines.py,pipeline/test_review_revise.py,pipeline/actions/test_review_action_single_file.py,pipeline/actions/test_review_action.py,pipeline/actions/test_review\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep def |display_result|persist\\.run|save=|def run_recipe_cli|diff|BuiltinReviewTemplate in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review_recipe.py"
  - "grep def _run_review_command|display_result\\(|def display_result|run_recipe_cli\\(|max_|--max|def _resolve_model_and_profile|BuiltinReviewTemplate.CODE|diff_range|files= in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep def build_review_revise_definition|def run_review_revise|P6|round_scope|review_revise|yaml|StepTypeName|\"review\"|template=|\\{\"review\" in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^def |_table\\(|heading|Heading|HEADING|\\.format\\(|f\"### |f\"## |lines\\.append|_TABLE|TITLE|by recipe in /Users/manta/source/repos/manta/squadron/src/squadron/stats/outcome_report.py"
  - "grep def test_|ReviewOutcomes|OutcomeFinding\\(|carried in /Users/manta/source/repos/manta/squadron/tests/stats"
  - "grep def _findings_block|outcome|answer|number|enumerate in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/review/persistence.py"
  - "grep _KNOWN_KEYS|def expand|def validate|findings-addressed|_validate_findings_addressed_gates|conflicts|review: in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps"
  - "grep REVIEW_CALL_TIMEOUT_KEY\\s*=|review\\.call_timeout_s in /Users/manta/source/repos/manta/squadron/src/squadron/config"
  - "list_files project-documents/user/reference/review-recall-results/** in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/reference/review-recall-results/20261122-martian/* in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/reference/review-recall-results/*.yaml in /Users/manta/source/repos/manta/squadron"
  - "grep REVIEW_LABEL|REVIEW_CASES|REVIEW_SAVE|skip|exists|out/|logs/|haiku-line-pass|judge|-f |\\[ -e|\\[ -f in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/run_review.sh"
  - "grep argparse|add_argument|def main|json|findings|outside|sys.argv|def convert|\\.md|label in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/convert.py"
  - "grep . in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/e12.py"
  - "list_files project-documents/user/reference/review-recall-results/20261122-martian/out/* in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/reference/review-recall-cases/*.yaml in /Users/manta/source/repos/manta/squadron"
  - "grep ^- id:  in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-cases"
  - "list_files src/squadron/{review/rounds,review/table_cells.py,pipeline/actions/review_rounds.py,pipeline/usage_capture.py,review/rounds/__init__.py,pipeline/review_revise.py} in /Users/manta/source/repos/manta/squadron"
  - "grep Not gating|## .*review|round_scope|Outside the change|Unreleased in /Users/manta/source/repos/manta/squadron"
  - "grep _changed_paths\\(|import .*_changed_paths|_changed_paths, in /Users/manta/source/repos/manta/squadron"
  - "grep diff_exclude_patterns in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep except |failed=True|ProviderError|ProviderTimeoutError|TimeoutError in /Users/manta/source/repos/manta/squadron/src/squadron/review/addressed/judge.py"
  - "grep \"disputed\": true in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/ten-cases-labels.json"
  - "grep from squadron\\.recipes\\.recipe_merge import|recipe_merge import \\(|_NO_VALUE|_cell|_table\\b|_ESCAPED in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def resolve_template_input_parts|diff_exclude|template\\.diff|get_template|def _resolve_diff|\"diff\" in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review_inputs.py"
  - "grep def resolve_template_input_parts in /Users/manta/source/repos/manta/squadron/src"
  - "grep diff_exclude|\"diff\"|\\bdiff\\b.*=|def resolve_template_input_parts|def _resolve_code|def _code in /Users/manta/source/repos/manta/squadron/src/squadron/review/template_inputs.py"
  - "grep \"--diff\"|\"--commit\"|'--commit'|'--diff' in /Users/manta/source/repos/manta/squadron/tests"
  - "grep verdict|CONCERN|FAIL|findings|Verdict\\.|structured|location in /Users/manta/source/repos/manta/squadron/tests/cli/test_review_commit.py"
  - "grep verdict|CONCERN|FAIL|Verdict\\.|location|findings in /Users/manta/source/repos/manta/squadron/tests/cli/test_review_recipe.py"
  - "grep verdict|CONCERN|FAIL|Verdict\\.|location:|### \\[|findings in /Users/manta/source/repos/manta/squadron/tests/review/test_cli_review.py"
  - "grep def review_finding|location=|def review_result in /Users/manta/source/repos/manta/squadron/tests/cli/test_review_recipe.py"
  - "grep IMPOSED|DERIVED|STATED|UNKNOWN = |class VerdictSource|prior_outputs:|iteration:|resolver:|usage_capture:|cwd: in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep typer\\.Option\\(\\s*$|\"--param\"|\"-p\"|\"--max-cost\"|\"-v\"|\"--verbose\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep async def _execute_review|save_review|persist|_save|write_review|save_review_result|save_review_file in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep Not gating|not gating in /Users/manta/source/repos/manta/squadron/docs"
  - "grep see the Recipe section|(see the Recipe section) in /Users/manta/source/repos/manta/squadron"
  - "grep \"name\" in /Users/manta/source/repos/manta/squadron/project-documents/user/reference/review-recall-results/20261122-martian/cases.json"
sectionsInDocument: 34
sectionsCovered: 7
sectionsNotCovered:
  - "Task 1: Move the table-cell helpers (component table) \u2014 Effort 1"
  - "Task 2: Test fixture \u2014 a real git repository with every hunk shape \u2014 Effort 2"
  - "Task 3: Changed-line ranges (D1) \u2014 Effort 2"
  - "Task 4: The gating rule and the model fields (D1, D2, D5 reasons) \u2014 Effort 3"
  - "Task 5: The review file, JSON and terminal (D2) \u2014 Effort 3"
  - "Task 6: The `round_scope` key and its refusals (D4) \u2014 Effort 2"
  - "Task 7: Wire change 1 into the review paths (D2, D3) \u2014 Effort 3"
  - "Task 8: Turn it on in `P6`, `P56` and `P456` (D3, D4) \u2014 Effort 1"
  - "Task 9: Stamp `review_range_end` (D5) \u2014 Effort 2"
  - "Task 10: Carried-finding fields, the tag line and its parse (D7) \u2014 Effort 2"
  - "Task 11: Pure later-round rules (D6, D7) \u2014 Effort 3"
  - "Task 12: The round instructions in the prompt (D5) \u2014 Effort 1"
  - "Task 13: `judge_residue` parameters and the usage sum (D6) \u2014 Effort 2"
  - "Task 14: Resolve the round (D4, D5 steps 1\u20132) \u2014 Effort 3"
  - "Task 15: The open check (D6) \u2014 Effort 3"
  - "Task 16: Compose, render and the no-reviewer result (D5 steps 5\u20136, D7) \u2014 Effort 3"
  - "Task 17: Wire the later round into both review paths (D5, D6) \u2014 Effort 3"
  - "Task 18: A round with no reviewable file (D5 step 6) \u2014 Effort 2"
  - "Task 19: Executor tests for resume and `--max` (D4) \u2014 Effort 2"
  - "Task 20: Label carried findings for the reviser (D7) \u2014 Effort 1"
  - "Task 21: Carried findings in the outcome record and report (D8) \u2014 Effort 2"
  - "Task 22: Docs and CHANGELOG \u2014 Effort 1"
  - "Task 23: The template paragraph \u2014 Effort 1"
  - "Task 24: Walkthrough and final checks \u2014 Effort 3"
  - "Task 25: The measurement scripts (D9) \u2014 Effort 2"
  - "Task 26: Run and score both templates (D9) \u2014 Effort 3"
  - "Task 27: Apply the rule and record it (D9) \u2014 Effort 2"
effort: xhigh
turns: 112
promptTokens: 11626171
cachedTokens: 11294477
cacheWriteTokens: 331576
completionTokens: 202510
durationSeconds: 882.5
costUsd: 1.244967
costBasis: provider
runId: run-20261215-p5-a890d3ea
squadronVersion: 0.25.14
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Task 4 expects an incomplete recipe to stay FAIL, but `merged_verdict` returns UNKNOWN"
    location: "project-documents/user/tasks/954-tasks.later-review-rounds-look-only-at-what-changed.md:86"
  - id: F002
    severity: concern
    category: correctness
    summary: "Pipeline reviews have no source for the template's exclude patterns, so a round that changed only excluded files calls the reviewer"
    location: "src/squadron/pipeline/actions/review.py:552"
  - id: F003
    severity: concern
    category: correctness
    summary: "A judge `addressed` on an earlier finding with an `unverified` location closes it with no file evidence"
    location: "src/squadron/review/addressed/verification.py:86-92"
  - id: F004
    severity: concern
    category: completeness
    summary: "Task 24 does not check the round's recorded inputs"
    location: "project-documents/user/tasks/954-tasks.later-review-rounds-look-only-at-what-changed.md:241"
  - id: F005
    severity: concern
    category: verification
    summary: "Task 25's check cannot pass as written: the labels file has disputed rows that a JSON-only counter never sees"
    location: "project-documents/user/tasks/954-tasks.later-review-rounds-look-only-at-what-changed.md:247"
  - id: F006
    severity: note
    category: documentation
    summary: "The `carried-from:` tag moves to the first body line, but the design still shows it after `location:`"
    location: "project-documents/user/tasks/954-tasks.later-review-rounds-look-only-at-what-changed.md:134"
  - id: F007
    severity: note
    category: correctness
    summary: "Task 15's `compute_diff_since` call omits the required `cwd`"
    location: "src/squadron/review/addressed/screens.py:86"
  - id: F008
    severity: note
    category: test-coverage
    summary: "No test covers a git failure in the open check"
    location: "project-documents/user/tasks/954-tasks.later-review-rounds-look-only-at-what-changed.md:179"
  - id: F009
    severity: note
    category: error-handling
    summary: "Earlier-round finding dicts from runs begun before the upgrade lack `description` and `carried_from`"
    location: "src/squadron/pipeline/actions/review.py:924"
  - id: F010
    severity: note
    category: correctness
    summary: "Round 0 is falsy, so a `carried_from` check must test `is not None`"
    location: "project-documents/user/tasks/954-tasks.later-review-rounds-look-only-at-what-changed.md:206"
  - id: F011
    severity: note
    category: documentation
    summary: "Task 17's stated reason for ordering is wrong: classification takes a flag, not the range"
    location: "project-documents/user/tasks/954-tasks.later-review-rounds-look-only-at-what-changed.md:191"
  - id: F012
    severity: note
    category: scope
    summary: "`sq review pr` runs a code review with a diff and the plan does not mention it"
    location: "src/squadron/cli/commands/review_pr.py:390"
  - id: F013
    severity: note
    category: proportionality
    summary: "Task 16 bundles composition, the no-reviewer result and file rendering"
    location: "project-documents/user/tasks/954-tasks.later-review-rounds-look-only-at-what-changed.md:181"
  - id: F014
    severity: note
    category: completeness
    summary: "Task 14's list of test edits leaves out the import and one use of `_changed_paths`"
    location: "tests/review/test_git_utils.py:25"
---

# Review: tasks — slice 954

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Task 4 expects an incomplete recipe to stay FAIL, but `merged_verdict` returns UNKNOWN

Line 84 says D2's verdict rule goes "through `merged_verdict` with `complete` taken from `result.recipe` … so an incomplete recipe never passes". Line 86 then requires "an incomplete recipe whose only finding moves stays FAIL". The named function does not do that. `merged_verdict` (`src/squadron/recipes/recipe_merge.py:134-139`) returns `verdict_from_findings(findings)` and, when the recipe is incomplete, maps PASS to UNKNOWN. With the only finding moved, `verdict_from_findings([])` is PASS (`src/squadron/review/parsers.py:150-167`), so the verdict goes from FAIL to UNKNOWN. The test as written fails against the rule as written. The task must choose UNKNOWN (the rule as written) or a FAIL floor (a new rule the design does not state). Design D2 (line 161) says `verdict_from_findings`, not `merged_verdict`, so the choice should also be stated against the design.

### [CONCERN] Pipeline reviews have no source for the template's exclude patterns, so a round that changed only excluded files calls the reviewer

Task 14 passes `[*round_exclusions(), *exclude_patterns]` to `changed_paths` (line 171) and takes `exclude_patterns` as a parameter of `resolve_round` (line 169). Neither line says where a pipeline review gets them. `_resolve_rules` reads `inputs.get("diff_exclude_patterns")` (review.py:552). In a pipeline that key is set only from step params, through `_INPUT_PASSTHROUGH_KEYS` (review.py:109-115). `_base_inputs` (review.py:494-509) and `resolve_template_input_parts` (`src/squadron/review/template_inputs.py`) do not add the template's defaults. The template's list (`src/squadron/data/templates/code.yaml:102-115`) reaches the reviewer only inside `review_client.py:214`. The CLI copies it into inputs (`cli/commands/review.py:1552`). So as written, a round whose only changes are `.md` or `.yaml` files counts as reviewable and calls the reviewer. Design test case line 419 says it must not. The first-review guards (review.py:564 and 570) have the same gap today. Task 14 should name the source (the template's `diff_exclude_patterns`, read by the action) and say whether the first-review guards get the same fix.

### [CONCERN] A judge `addressed` on an earlier finding with an `unverified` location closes it with no file evidence

`verify_outcomes` downgrades an `addressed` claim only when the finding has a real location and the round did not touch its file (lines 86-92). An `unverified` location is exempt, and the docstring says such a finding "is left as the judge reported it" (lines 57-59). Under D6's table, `addressed` closes the finding (design line 239). The design's risk mitigation says "everything short of a verified `addressed` stays open" (design line 455), and D6 says "Open is the fail-closed direction" (design line 248). These conflict for findings with no location. The parser normalizes any omitted location to `unverified` (`src/squadron/review/parsers.py:238-263`), so this is normal use. Task 15 (lines 178-179) follows the table and tests only touched-file `addressed`. A finding with no location can therefore close on the judge's word alone. Task 15 should keep unverified `addressed` open, or the design should amend line 239 and say why it closes.

### [CONCERN] Task 24 does not check the round's recorded inputs

Design walkthrough 3 (design line 385) and integration requirement 1 (design line 364) require the round's recorded inputs to hold a diff range between two shas, not the merge-base range. Task 24 line 241 lists the round file's shape and the two `review_range_end` values in run state, but not the round's recorded inputs. Task 17's unit test (line 196) checks the reviewer's `diff` argument, which is a different check. Add the recorded-inputs check to line 241.

### [CONCERN] Task 25's check cannot pass as written: the labels file has disputed rows that a JSON-only counter never sees

Line 247 requires the new script on `haiku-line-pass-verified` to give "`e12.py`'s hit counts". `e12.py` prints two views (`e12.py:43-51`). Its "with disputed" view adds each run's Disputed rows from the `.md` (`e12.py:28-30`). `ten-cases-labels.json` has 49 entries with `"disputed": true`, and `e12.py` checks every label against a finding (`e12.py:32-38`). The new script reads only JSON `findings` plus `outside_change` (line 246), so those 49 labels match nothing. The check can pass only against the "without disputed" view, and the task does not say so. Line 255 does not say whether Task 26's labels cover disputed rows. Name the view in line 247 and state the basis in line 255.

### [NOTE] The `carried-from:` tag moves to the first body line, but the design still shows it after `location:`

The writer emits no `location:` line in a finding body (`src/squadron/review/persistence.py:787-796`), so design line 253 ("after `location:`") and the API example (design lines 323-325) cannot be built as written. Task 10 handles this correctly and says to note it under the task. The BLOCKED rules say a design detail is fixed by updating the design, so update design lines 253 and 323-325 to match.

### [NOTE] Task 15's `compute_diff_since` call omits the required `cwd`

The signature is `compute_diff_since(base_ref, *, cwd, paths=())`, with `cwd` keyword-only and required. Task 15 line 178 writes `compute_diff_since(<earlier end>, paths=[...])`. Add `cwd=context.cwd`. A literal copy raises TypeError at runtime.

### [NOTE] No test covers a git failure in the open check

Design D6 step 1 (design line 225) says a git failure leaves every earlier finding open, with a WARNING. Task 15's tests (line 179) cover the judge's failures and an empty diff. The technical requirements (design line 358) name only `compute_changed_lines`. `compute_diff_since` reports failure through `RoundDiff.failed_command` and does not raise (`screens.py:86-123`), so the implementer must check that field. Add the test.

### [NOTE] Earlier-round finding dicts from runs begun before the upgrade lack `description` and `carried_from`

`_finding_dicts` writes `sf.__dict__` (review.py:924-926). Task 10 adds two keys to `StructuredFinding`. An earlier review stored in a run that was paused before the upgrade and resumed after it has dicts without those keys. Task 11 line 145 reads `description` directly, so the later round raises KeyError. The step's `execute` catches that and fails the step (review.py:254-256), so nothing is corrupted. Task 11 should read both keys with `.get` (its "when set" wording already implies this) and test with a pre-slice dict.

### [NOTE] Round 0 is falsy, so a `carried_from` check must test `is not None`

A finding carried from round 0 is the common case (design line 325). Task 20 line 206 ("a finding with `carried_from` set") and Task 21 line 216 ("sets it from the dict's `carried_from`") invite `if finding.get("carried_from"):`, which treats 0 as unset. The round-0 tests at lines 207 and 218 would catch it, but the text should say `is not None`. Task 11 line 145 ("when set") has the same risk.

### [NOTE] Task 17's stated reason for ordering is wrong: classification takes a flag, not the range

Line 191 says `resolve_round` runs before `_classify_recipe` "so classification still sees the whole range". `_classify_recipe(context, template, has_diff, no_tools)` takes only the boolean `has_diff` (`src/squadron/pipeline/actions/review.py:436-438`) and never reads the range. The order is still right, because Task 18 places the no-reviewer check after classification. Correct the stated reason.

### [NOTE] `sq review pr` runs a code review with a diff and the plan does not mention it

`sq review pr` reads the template's `diff_exclude_patterns` (review_pr.py:390) and passes them as inputs (line 415), so it is a code review with a diff. Task 7 (line 110) names only `cli/commands/review.py` and `review_recipe.py`, and design D3 says `sq review code`. The omission matches the design. The task should still say it is out of scope, so an implementer does not add the rule there.

### [NOTE] Task 16 bundles composition, the no-reviewer result and file rendering

Task 16 (Effort 3) has four bullets across three modules and seven test scenarios. The rendering bullet (line 185) could be its own small task after composition, with its own tests, so each task covers one module's worth of change. This is optional.

### [NOTE] Task 14's list of test edits leaves out the import and one use of `_changed_paths`

Line 167 says to update "the two `patch(...)` targets". The same file imports `_changed_paths` at line 25 and uses it at line 795 (`real = _changed_paths`). The mechanical-update rule (line 43) covers both. Read literally, though, the list leaves the module failing at import after the rename.

### Run Digest

- Response length: 30268 chars
- Response is newline-free: no
- Tool calls made: 111
- Tool calls failed: 3
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 112
- Tokens — prompt / cached / cache write / completion / reasoning: 11626171 / 11294477 / 331576 / 202510 / not computed
- Duration: 882.5 s
- Cost: $1.24 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 14
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 14
- Finding-shaped matches — surviving validation: 14

## Resolution

- Finding 1 (concern): fixed. Tasks 4 and 16 expect UNKNOWN, as `merged_verdict` rules for an incomplete recipe, and Task 4 notes that this uses `merged_verdict` where D2 names `verdict_from_findings`.
- Finding 2 (concern): fixed. In Task 14, `resolve_round` takes the template and excludes `template.diff_exclude_patterns`, the source `review_client` uses. The first-review guards are unchanged, since `review_client` already refuses an all-excluded first review.
- Finding 3 (concern): fixed. In Task 11, `is_open` keeps `addressed` open when the earlier finding's location is `unverified` (only a verified `addressed` closes, per D6's fail-closed rule), and Task 15 tests it.
- Finding 4 (concern): fixed. The "Earlier findings" section opens with `Round diff: <earlier end>..<this end>.`, Task 16 tests it, and Task 24 checks it against the two run-state shas. No review file records the diff range today.
- Finding 5 (concern): fixed. Task 25 is checked against `e12.py`'s "without disputed" view, and Task 26 states that `haiku-line-pass` has no verifier, so there are no disputed rows to label.
- Finding 6 (note): no change. The task already says to note the placement change under Task 10 when implementing it.
- Finding 7 (note): corrected. Task 15's call now passes `cwd=cwd`.
- Finding 8 (note): no change. No material added for a note.
- Finding 9 (note): no change. No material added for a note.
- Finding 10 (note): no change. No material added for a note.
- Finding 11 (note): corrected. Removed the wrong ordering reason from Task 17.
- Finding 12 (note): no change. No material added for a note.
- Finding 13 (note): no change. The previous round already split this work; no further split was requested by a concern.
- Finding 14 (note): corrected. Task 14 now names every reference in `tests/review/test_git_utils.py` (the import, the direct calls and the patch targets).
