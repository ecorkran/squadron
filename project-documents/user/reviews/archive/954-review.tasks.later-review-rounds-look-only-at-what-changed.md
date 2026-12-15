---
docType: review
layer: project
reviewType: tasks
slice: later-review-rounds-look-only-at-what-changed
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/tasks/954-tasks.later-review-rounds-look-only-at-what-changed.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261215
dateUpdated: 20261215
reviewedSha: c8f49d2e86b79301cbb82df3468cc0dbe0a59b6f
reviewedBlob: ad2541dff9ecfc36e8af3f695756358d63a7b1ea
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 114
injected:
  - key: input
    path: "project-documents/user/tasks/954-tasks.later-review-rounds-look-only-at-what-changed.md"
    chars: 37386
    sha256: 67690462d4041656867759d17e56e982fc312eb7e6aa5e65a1aeea03dc1f3795
    whole: true
  - key: against
    path: "project-documents/user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md"
    chars: 42908
    sha256: 286f9e989bb2c9be450e06390e04bdaffd4b97923dbad33877be1f08601bdf7d
    whole: true
filesRead:
  - "src/squadron/review/models.py"
  - "src/squadron/data/pipelines/P6.yaml"
  - "/Users/manta/.claude/projects/-Users-manta-source-repos-manta-squadron/cf547255-7371-4d0a-9d85-4beddb89d804/tool-results/toolu_015SaMFDEXR9HZAq8TzwWJTe.txt"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/review/persistence.py"
  - "src/squadron/pipeline/actions/review_outputs.py"
  - "src/squadron/review/git_utils.py"
  - "src/squadron/review/addressed/screens.py"
  - "src/squadron/pipeline/actions/findings_addressed/judge.py"
  - "tests/pipeline/actions/test_review_action_single_file.py"
  - "src/squadron/cli/commands/review.py"
  - "src/squadron/cli/commands/review_recipe.py"
  - "src/squadron/review/builders/code.py"
  - "src/squadron/pipeline/actions/dispatch.py"
  - "src/squadron/metrology/review_outcome_models.py"
  - "src/squadron/pipeline/actions/review_outcomes.py"
  - "src/squadron/pipeline/steps/review.py"
  - "src/squadron/pipeline/review_revise.py"
  - "src/squadron/data/pipelines/P456.yaml"
  - "src/squadron/data/pipelines/P56.yaml"
  - "src/squadron/pipeline/steps/phase.py"
  - "src/squadron/review/addressed/models.py"
  - "src/squadron/pipeline/actions/findings_addressed/screens.py"
  - "src/squadron/review/addressed/verification.py"
  - "src/squadron/review/addressed/judge.py"
  - "src/squadron/data/templates/code.yaml"
  - "tests/review/test_builtin_code.py"
  - "tests/metrology/test_review_category_sync.py"
  - "project-documents/user/reference/review-recall-results/20261122-martian/run_review.sh"
  - "project-documents/user/reference/review-recall-results/20261122-martian/e12.py"
  - "project-documents/user/reference/review-recall-results/20261122-martian/ten-cases-labels.json"
  - "src/squadron/pipeline/actions/review_recipe.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/recipes/recipe_merge.py"
  - "src/squadron/review/parsers.py"
  - "src/squadron/review/review_client.py"
  - "tests/cli/test_review_recipe.py"
  - "src/squadron/review/coverage.py"
searches:
  - "list_files src/squadron/review/**/*.py in ."
  - "list_files src/squadron/pipeline/actions/**/*.py in ."
  - "list_files project-documents/user/reference/review-recall-results/** in ."
  - "grep findings-addressed in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep ^(def |class |_ESCAPED_CELL_CHARS|_NO_VALUE|_cell|_table|[A-Z_]+ = ) in /Users/manta/source/repos/manta/squadron/src/squadron/recipes/recipe_merge.py"
  - "grep _NO_VALUE|_cell\\(|_table\\(|_ESCAPED_CELL_CHARS in /Users/manta/source/repos/manta/squadron/src"
  - "grep _changed_paths|def run_git|def resolve_slice_diff_range|def compute_diff_since|def screen_byte_identical|def verify_outcomes|def diff_touches|def _one_line|def one_line|def _match_key|def match_key|def screen_exact_match|def read_findings|def latest_review|def judge_residue|def _resolve_model|def re\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep category: |location: |No specific findings|NO_GATING_FINDINGS_LINE|REVIEWS_DIR|conflicts-with|No gating findings|## Findings|def _write_finding|def _finding|def .*finding in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep ^def |^class |^    def stamp|^[A-Z_]+ =  in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/usage_capture.py"
  - "grep class ActionContext|prior_outputs|iteration|cwd: str|usage_capture in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/models.py"
  - "grep see the Recipe section|No specific findings|No gating findings|NO_GATING_FINDINGS_LINE|test_optional_inputs|\"raw_category\"|conflicts_with in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \"location_verified\"|\"structured_findings\"|\"findings\": \\[|sf\\.__dict__|__dict__ in /Users/manta/source/repos/manta/squadron/tests"
  - "grep set\\(d\\)|set\\(payload\\)|sorted\\(d\\)|\\.keys\\(\\)\\) ==|\"statedVerdict\"|\"verdictSource\"|\"fallback_used\"\\]|== set\\(|EXPECTED_KEYS|JSON_KEYS|_KEYS = \\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def _display_terminal|No specific findings|early return|if not result.findings|return$|def display_result|def _run_review_command|apply|--files|--commit|--max|--diff|def _run_recipe|run_recipe_cli|persist\\.run|def review_code in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep def _display_terminal|No specific findings|def _run_review_command|def display_result|\"--commit\"|\"--files\"|\"--json\"|\"--diff\"|def review_code|def _review_code|run_recipe_cli|display_result\\(|persist\\.run|run_review_with_profile\\(|def review_|@review_app|command\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep \"--max\"|\"-p\"|\"--param\"|\"--max-cost\"|\"--json\"|def run_pipeline|\"-m\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep _KNOWN_KEYS|def validate|def expand|conflicts-with|def _validate_findings_addressed_gates|def _findings_block|def _outcome_finding|class OutcomeFinding|class OutcomeRecord|def open_outcomes|REVIEW = |def _fence_for|Run `git diff`|git diff|def build|optional_inputs|earlier|round_scope in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^def |^class |^[A-Z_]+ = |heading|Table|table|answered|findings in /Users/manta/source/repos/manta/squadron/src/squadron/stats/outcome_report.py"
  - "grep review|_KNOWN_KEYS = |def validate|def expand in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/phase.py"
  - "list_files tests/{pipeline/test_loop_validation.py,pipeline/test_convergence_resume.py,pipeline/test_findings_addressed_e2e.py,pipeline/test_findings_addressed_judge.py,pipeline/actions/test_review_action.py,pipeline/actions/test_review_recipe.py,pipeline/test_builtin_pipelines.py,pipeline/test_review_revise.p\u2026 in ."
  - "list_files src/squadron/{pipeline/usage_capture.py,review/addressed/judge.py,review/addressed/__init__.py,stats/outcome_report.py,metrology/review_ingest.py,review/rounds/*,pipeline/actions/review_rounds.py,review/table_cells.py,data/templates/judge*.yaml,data/templates/code.yaml,data/pipelines/P56.yaml,data/p\u2026 in ."
  - "grep build_review_revise_definition|def _judge_model|JUDGE_TEMPLATE_NAME|judge_residue\\(|judge_residue_core\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep UNVERIFIED_LOCATION\\s*=|call_timeout_s|TimeoutError|timeout|asyncio\\.wait_for|except .*Error|def _judge_model|class JudgeLegResult|failed: bool|review_result: |usage in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep call_timeout|REVIEW_CALL_TIMEOUT_KEY|ProviderTimeoutError|wait_for in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep You are a code reviewer|Choosing the `location:`|Category vocabulary|system_prompt.*code|\"code.yaml\"|code\\.yaml in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def resolve_reviews_dir|REVIEWS_DIR|pr|def _.*dir in /Users/manta/source/repos/manta/squadron/src/squadron/review/reviews_dir.py"
  - "list_files project-documents/user/reference/review-recall-results/20261122-martian/* in ."
  - "list_files project-documents/user/reference/review-recall-results/{ANSWERS.yaml,20261122-martian/*/*} in ."
  - "list_files project-documents/user/reference/review-recall-results/*.yaml in ."
  - "list_files project-documents/user/reference/review-recall-results/20261122-martian/out/*haiku-line-pass* in ."
  - "grep from squadron\\.recipes\\.recipe_merge import|recipe_merge\\._|_NO_VALUE|_ESCAPED_CELL_CHARS|import _cell|_table\\b in /Users/manta/source/repos/manta/squadron/tests"
  - "grep not_gating|Not gating|No specific findings in /Users/manta/source/repos/manta/squadron/tests/cli"
  - "grep stamp\\(|UsageRecord|def run_recipe_part|to_action_result\\(|def run_recipe_review|save\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review_recipe.py"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/review/persistence.py"
  - "grep round_scope|review_range_end|outside_change|carried_from|earlier_findings|round_exclusions|NO_REVIEWER_CALLED_LINE|RoundScope in /Users/manta/source/repos/manta/squadron"
  - "grep write-tree|def resolve_slice_diff_range|TWO_DOT =|THREE_DOT =|GIT_INDEX_FILE in /Users/manta/source/repos/manta/squadron/src/squadron/review/git_utils.py"
  - "grep latest_review\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files {docs/PIPELINES.md,CHANGELOG.md,src/squadron/metrology/review_ingest.py} in ."
  - "grep prior_iteration_step_outputs|visible_step_outputs|prior_outputs=|def _not_converging_result|on_not_converging is None|on_not_converging is not None|if loop_config.on_not_converging in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep running_prior|earlier_rounds\\b.*=|pre_loop_step_outputs = in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep partial|^class UsageRecord|^    [a-z_]+: .*=|^    [a-z_]+: [A-Za-z|\\[\\] ]+$ in /Users/manta/source/repos/manta/squadron/src/squadron/core/usage.py"
  - "grep ^model:|^name:|^inputs|optional|required in /Users/manta/source/repos/manta/squadron/src/squadron/data/templates/judge-findings-addressed.yaml"
  - "grep findings|structured|frontmatter|def _ingest_findings|carried in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/review_ingest.py"
  - "grep location_verified=|location_verified =|def _verify_location|def verify_location|def check_location|def _location_verified in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^def |cwd: str \\| None|cwd=cwd|, cwd\\)|_check_locations|_verify_citations|verify_citations|check_citations in /Users/manta/source/repos/manta/squadron/src/squadron/review/parsers.py"
  - "grep _check_cited_paths\\(|_check_diff_membership\\(|parse_review_output\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep diff_files|diff_files = in /Users/manta/source/repos/manta/squadron/src/squadron/review/review_client.py"
  - "list_files tests/{__init__.py,review/__init__.py,review/rounds/*,pipeline/actions/__init__.py,pipeline/__init__.py,metrology/__init__.py} in ."
  - "grep judge_residue_core|run_review_with_profile\"|_RUN_REVIEW =|patch\\( in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_findings_addressed_judge.py"
  - "grep \\\"diff\\\"\\]|\\\"diff\\\":|inputs\\[\\\"diff\\\"\\]|\\\"diff\\\" *:|commit_diff_spec|def _review_code_inputs|if commit in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep \"--diff\"|\"--commit\"|diff=|--diff in /Users/manta/source/repos/manta/squadron/tests/cli"
  - "grep \"--diff\"|\"--commit\" in /Users/manta/source/repos/manta/squadron/tests"
  - "grep findings|location|\\.md|verdict|assert in /Users/manta/source/repos/manta/squadron/tests/cli/test_review_commit.py"
  - "grep location|CONCERN|FAIL|Severity\\.|findings|\"--diff\"|\"--commit\"|def test_ in /Users/manta/source/repos/manta/squadron/tests/cli/test_review_scope.py"
  - "grep \"--diff\"|review_finding\\(|location=|def test_ in /Users/manta/source/repos/manta/squadron/tests/cli/test_review_recipe.py"
  - "grep def review_finding|location|def _code\\(|def repo\\(|git\\\", \\\"commit|write_text|\\.py\\\" in /Users/manta/source/repos/manta/squadron/tests/pipeline/actions/line_pass_support.py"
  - "grep def review_finding|location=|def _finding in /Users/manta/source/repos/manta/squadron/tests"
  - "grep import.*review_finding|review_finding,|^from .* import \\($|def review_finding|review_finding = in /Users/manta/source/repos/manta/squadron/tests/cli/test_review_recipe.py"
  - "grep def review_finding|location in /Users/manta/source/repos/manta/squadron/tests/recipes/support.py"
  - "grep def _code\\(|def repo\\(|HEAD~1|write_text|git\\\", \\\"commit\\\"|_git\\(repo, \\\"add\\\"|src/|def _commit in /Users/manta/source/repos/manta/squadron/tests/cli/test_review_recipe.py"
  - "grep def defect_repo|src/app.py|write_text|lines|\\\"\\\\n\\\"\\.join in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \"P6\"|'P6'|P6\\.yaml|build_review_revise_definition|CODE\\)|BuiltinReviewTemplate.CODE in /Users/manta/source/repos/manta/squadron/tests"
  - "grep run_review_with_profile|ReviewAction|def test_|dry-run|patch\\(|_stub|monkeypatch.setattr in /Users/manta/source/repos/manta/squadron/tests/cli/test_run_until.py"
  - "grep run_review_with_profile|ReviewAction|monkeypatch.setattr|patch\\( in /Users/manta/source/repos/manta/squadron/tests/cli/commands/test_run_lock_cli.py"
  - "grep impose_diff_coverage|impose_output_coverage|VerdictSource.IMPOSED in /Users/manta/source/repos/manta/squadron/src/squadron"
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
turns: 115
promptTokens: 15110137
cachedTokens: 14751107
cacheWriteTokens: 358912
completionTokens: 198750
durationSeconds: 876.9
costUsd: 1.457085
costBasis: provider
runId: run-20261215-p5-a890d3ea
squadronVersion: 0.25.14
findings:
  - id: F001
    severity: fail
    category: correctness
    summary: "D2's verdict rule can pass an incomplete recipe (Tasks 4, 16)"
    location: "src/squadron/recipes/recipe_merge.py:134"
  - id: F002
    severity: concern
    category: interface
    summary: "`round_exclusions()` has no `cwd` parameter, and the saved-directory premise is wrong (Task 3)"
    location: "src/squadron/review/persistence.py:1020"
  - id: F003
    severity: concern
    category: correctness
    summary: "\"`None` when either git call fails\" leaves refused calls unspecified (Task 3)"
    location: "src/squadron/review/git_utils.py:44"
  - id: F004
    severity: concern
    category: correctness
    summary: "Whole-range changed lines are never specified (Task 4)"
    location: "project-documents/user/tasks/954-tasks.later-review-rounds-look-only-at-what-changed.md:83"
  - id: F005
    severity: concern
    category: sequencing
    summary: "A no-reviewer round never stamps `review_range_end` (Task 18)"
    location: "project-documents/user/tasks/954-tasks.later-review-rounds-look-only-at-what-changed.md:197"
  - id: F006
    severity: concern
    category: sequencing
    summary: "Tasks 17 and 18 disagree on where the no-reviewer check goes (Tasks 17, 18)"
    location: "src/squadron/pipeline/actions/review.py:330"
  - id: F007
    severity: concern
    category: correctness
    summary: "Task 12 names one `git diff` sentence; the builder has two (Task 12)"
    location: "src/squadron/review/builders/code.py:91"
  - id: F008
    severity: concern
    category: test-coverage
    summary: "Ten-case runs omit `REVIEW_SAVE=1`, which the hit counter needs (Task 26)"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/e12.py:24"
  - id: F009
    severity: concern
    category: correctness
    summary: "The ten-case count and the public-set count score different findings (Tasks 25, 26)"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/e12.py:25"
  - id: F010
    severity: note
    category: interface
    summary: "`compute_diff_since` requires `cwd=` (Task 15)"
    location: "src/squadron/review/addressed/screens.py:86"
  - id: F011
    severity: note
    category: correctness
    summary: "`carried_finding` drops three fields the earlier dict holds (Task 11)"
    location: "src/squadron/review/models.py:527"
  - id: F012
    severity: note
    category: correctness
    summary: "Dict severities need `.upper()` before `Severity` (Task 11)"
    location: "src/squadron/pipeline/actions/review_outcomes.py:304"
  - id: F013
    severity: note
    category: correctness
    summary: "A reviewer's `carried-from:` text is cleared only in later rounds (Task 16)"
    location: "src/squadron/review/parsers.py:874"
  - id: F014
    severity: note
    category: correctness
    summary: "A later round relabels an IMPOSED verdict as DERIVED (Task 16)"
    location: "src/squadron/review/coverage.py:87"
  - id: F015
    severity: note
    category: test-coverage
    summary: "The category-sync test reads only up to the next blank line (Task 23)"
    location: "tests/metrology/test_review_category_sync.py:24"
  - id: F016
    severity: note
    category: test-coverage
    summary: "Task 12's test pin is a membership check (Task 12)"
    location: "tests/review/test_builtin_code.py:39"
  - id: F017
    severity: note
    category: scope
    summary: "Scope: 27 tasks, about 62 effort points (whole file)"
    location: "project-documents/user/tasks/954-tasks.later-review-rounds-look-only-at-what-changed.md"
  - id: F018
    severity: pass
    category: correctness
    summary: "Moved findings leave every consumer without further changes (Task 4)"
    location: "src/squadron/review/models.py:527"
  - id: F019
    severity: pass
    category: correctness
    summary: "Line citations are verified on the pipeline and CLI paths (Task 4)"
    location: "src/squadron/review/review_client.py:368"
  - id: F020
    severity: pass
    category: correctness
    summary: "The earlier-review lookup returns the previous iteration's review (Task 17)"
    location: "src/squadron/pipeline/executor.py:2109"
  - id: F021
    severity: pass
    category: correctness
    summary: "Task 10's writer claim holds (Task 10)"
    location: "src/squadron/review/persistence.py:790"
---

# Review: tasks — slice 954

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] D2's verdict rule can pass an incomplete recipe (Tasks 4, 16)

`merged_verdict` gives an incomplete recipe FAIL or UNKNOWN whatever its findings say. `INCOMPLETE_FAIL_NOTE` (line 47) states "an incomplete recipe cannot pass". Task 4 says `apply_gating_scope` "applies D2's verdict rule" (task line 83; design line 161). That rule re-derives the verdict from the remaining findings with source DERIVED, and a recipe's verdict is DERIVED. So when an incomplete recipe's only CONCERN-or-worse findings are moved outside the change, its FAIL becomes PASS. Task 16 (line 181) re-derives a later round's composed verdict the same way, so an incomplete recipe passes there too. The fix is to re-derive with `merged_verdict(findings, complete)` in both places, and to add a test: an incomplete recipe whose only finding moves stays FAIL. The test list in Task 4 covers only a complete recipe.

### [CONCERN] `round_exclusions()` has no `cwd` parameter, and the saved-directory premise is wrong (Task 3)

Task 3 (line 73) declares `round_exclusions() -> tuple[str, ...]` with no arguments, yet says the reviews directory is "under `context.cwd`". Rule line 46 forbids `review/rounds/` from importing pipeline context, so the function needs a `cwd` parameter. Tasks 4 (line 83), 14 (line 169) and 15 (line 176) call it with no arguments. The premise is also off. The slice branch of `ReviewAction._save_part` calls `save_review_result` without `reviews_dir` (review.py:796–808), and that writes to `REVIEWS_DIR` relative to the process working directory (persistence.py:1020), not to `context.cwd`. The task needs to name the directory the file is actually written to, or make `_save_part` pass `Path(cwd) / REVIEWS_DIR` on the slice branch too.

### [CONCERN] "`None` when either git call fails" leaves refused calls unspecified (Task 3)

`run_git` returns `None` only when git cannot run or times out. A refusal, such as a bad ref, comes back as a `CompletedProcess` with a non-zero `returncode`; the docstring (lines 44–47) says callers must tell the two apart, and `_changed_paths` checks `returncode != 0` (line 562). Task 3's test "git failure (bad ref) → `None`" (line 75) fails unless the implementer checks the return code too. The task should say that either a `None` or a non-zero `returncode` from either call yields `None`.

### [CONCERN] Whole-range changed lines are never specified (Task 4)

Task 4 says `apply_gating_scope` "computes the changed lines (the round range with `round_exclusions()`)". It does not say how the whole range's changed lines are computed. Task 3 (line 72) says the whole range passes no exclusions. `outside_reason` needs both `whole` and `round`, and the function receives `whole_range`. The task should name both computations and say which one applies the exclusion.

### [CONCERN] A no-reviewer round never stamps `review_range_end` (Task 18)

Design D5 step 6 (design line 208) says the no-reviewer result's metadata includes `review_range_end`. Task 9 (lines 123–124) stamps it only on the reviewer paths, `_run_part` and `_run_recipe_part`. Task 18 routes the no-reviewer result through `finish_later_round`, `_save_part`, `_part_result` and `_folded`, and says nothing about the stamp. The next round then finds no `review_range_end` on the latest review and falls back to a whole-diff round with a WARNING. Change 2 then silently stops after any round that changed nothing reviewable. Task 18 needs the stamp, and a test that the round after a no-reviewer round is a later round.

### [CONCERN] Tasks 17 and 18 disagree on where the no-reviewer check goes (Tasks 17, 18)

In `_review`, the recipe is classified at line 330 and the model is chosen at line 337, both before `_resolve_rules` at line 338. Task 17 (line 189) puts `resolve_round` "before `_resolve_rules`". Task 18 (line 197) puts the no-reviewer check "before the recipe or the model is chosen". Following Task 17 literally leaves a no-reviewer round resolving the model and recipe, so it can fail on `ModelResolutionError` or a recipe refusal with no reviewer call. The task should place `resolve_round` before line 330.

### [CONCERN] Task 12 names one `git diff` sentence; the builder has two (Task 12)

`code_review_prompt` has two "Run `git diff`" sentences, one with pathspecs (line 91) and one without (line 96). `code.yaml` always sets `diff_exclude_patterns` (code.yaml:102), so the pathspec sentence is the one real review prompts contain. A change that replaces only "the sentence" (task line 151) and tests the no-exclusion branch leaves `git diff` in real round prompts. The task should replace both branches.

### [CONCERN] Ten-case runs omit `REVIEW_SAVE=1`, which the hit counter needs (Task 26)

`e12.py` reads each run's `.md` (line 24) and takes its disputed rows from that file. `run_review.sh` writes the `.md` only when `REVIEW_SAVE` is set (run_review.sh:31–38). Task 26's ten-case bullet (line 253) sets only `REVIEW_CASES`. The new template's ten-case runs would then have no `.md` for the counter to read. The bullet needs `REVIEW_SAVE=1`.

### [CONCERN] The ten-case count and the public-set count score different findings (Tasks 25, 26)

D9 (design line 285) scores the public set on "every finding the reviewer raised: the JSON `findings` plus `outside_change`". The ten-case count reads only `findings` (e12.py:25), and Task 25 (line 244) says it counts "hits per run and label" without mentioning moved findings. A real bug that D1 moves outside is a miss in the ten-case count and a hit in the public set. The rule could then turn on D1's behavior rather than the paragraph. The task should say whether ten-case labels include `outside_change` findings, and make both counts use the same basis.

### [NOTE] `compute_diff_since` requires `cwd=` (Task 15)

The signature is `compute_diff_since(base_ref, *, cwd, paths=())`. Task 15 (line 176) writes the call without `cwd`.

### [NOTE] `carried_finding` drops three fields the earlier dict holds (Task 11)

`structured_findings` (lines 527–543) puts `location_verified`, `raw_category` and `conflicts_with` on each finding dict. Task 11's `carried_finding` (line 144) rebuilds only severity, title, description, category and location. Carried findings in the next file then lose those values. The design (D7) lists the same five fields, so this may be intentional. If so, the task should say so. `conflicts_with` matters for the reviser's "conflicts with" hint (dispatch.py:1045–1046).

### [NOTE] Dict severities need `.upper()` before `Severity` (Task 11)

Dict severities are lowercase, and `Severity` values are uppercase, so `Severity("concern")` raises. `_outcome_finding` uses `Severity(str(...).upper())`. Task 11 (line 144) says "severity enum from the lowercase dict value" and should say `.upper()`.

### [NOTE] A reviewer's `carried-from:` text is cleared only in later rounds (Task 16)

Line 181 clears `carried_from` on a reviewer's findings only inside `finish_later_round`. The parser reads `carried-from:` from every review, as it reads `conflicts-with:` at parsers.py:874. A first review whose model writes the tag would produce a finding that the reviser labels carried and the outcome record marks carried. The code template does not teach the tag, so this is unlikely. The task should clear it in every round or state that it is accepted.

### [NOTE] A later round relabels an IMPOSED verdict as DERIVED (Task 16)

`impose_diff_coverage` caps a PASS to CONCERNS with source IMPOSED and a synthetic CONCERN (coverage.py:110–112). Task 16 (line 181) re-derives the verdict unconditionally with source DERIVED. The synthetic finding has no location and keeps gating, so the outcome stays CONCERNS, and only the label changes. D2 says IMPOSED never changes. The task should either keep IMPOSED while the imposed finding is present, or say the label changes.

### [NOTE] The category-sync test reads only up to the next blank line (Task 23)

`vocabulary_block` runs from "Category vocabulary:" to the next blank line, and it collects every backticked token there. The D9 paragraph contains backticked tokens such as `path:line` and `location:`. If it lands inside that list, `test_code_template_vocabulary_block_matches_the_enum_in_both_directions` fails. Task 23 (line 232) should say to put the paragraph after a blank line.

### [NOTE] Task 12's test pin is a membership check (Task 12)

`test_optional_inputs` asserts that `cwd`, `files` and `diff` are present. Adding `earlier_findings` needs no change to it. Task 12 (line 152) calls it an exact pin to update. This is harmless; the step's wording should be corrected or dropped.

### [NOTE] Scope: 27 tasks, about 62 effort points (whole file)

The size matches the design's four changes and ten decisions, so this is not overweight. Two merges would reduce churn: Task 19 is test-only and could fold into Task 18, and Task 1 could share Task 2's commit.

### [PASS] Moved findings leave every consumer without further changes (Task 4)

`structured_findings` is a derived property, so removing a finding from `findings` removes it from `ActionResult.findings` (via `_finding_dicts`), the frontmatter block, `to_dict()` and the reviser's feedback. Task 4 need not update any of them. Finding dicts and `finding_reviewers` stay aligned, because `_finding_dicts` zips them with `strict=True` (review.py:931–933) and Task 4 shrinks both.

### [PASS] Line citations are verified on the pipeline and CLI paths (Task 4)

`review_client` passes `cwd` to `parse_review_output` (review_client.py:368–377), and the parser sets `location_verified` (parsers.py:471–506, 1133–1134). D1's "checked" state is therefore reachable from `sq run` and `sq review code`.

### [PASS] The earlier-review lookup returns the previous iteration's review (Task 17)

`running_prior` starts as a copy of `prior_outputs`, and each completed action re-inserts its key at the end (executor.py:2215–2216). `latest_review(list(context.prior_outputs.values()))` therefore returns the implement review at iteration 1 and the previous iteration's review after that, as D4 says. The convergence check that also compares reviews is gated on `on_not_converging` (executor.py:1511), so carried findings do not reach it in P6, P56 or P456.

### [PASS] Task 10's writer claim holds (Task 10)

The body writer emits `### [SEVERITY] Title`, then the description and `-> file_ref`, with no `category:` or `location:` line. Placing `carried-from:` as the first body line is therefore correct, as Task 10 says.

### Run Digest

- Response length: 28619 chars
- Response is newline-free: no
- Tool calls made: 114
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 115
- Tokens — prompt / cached / cache write / completion / reasoning: 15110137 / 14751107 / 358912 / 198750 / not computed
- Duration: 876.9 s
- Cost: $1.46 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 21
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 21
- Finding-shaped matches — surviving validation: 21
