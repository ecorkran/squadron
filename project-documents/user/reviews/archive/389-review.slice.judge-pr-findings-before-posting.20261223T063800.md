---
docType: review
layer: project
reviewType: slice
slice: judge-pr-findings-before-posting
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261222
dateUpdated: 20261222
reviewedSha: 8dd2519cbf9b4b792956e2c09a481cf657b3c8c0
reviewedBlob: 8bd0865a1e4e302c204066dac970b9360b0bcba0
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 73
injected:
  - key: input
    path: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md"
    chars: 28989
    sha256: 7741242f22b96ca3433791d9dd7eb1d6320b18dcb1d688c68771be4b9b3621aa
    whole: true
  - key: against
    path: "project-documents/user/architecture/380-arch.pull-request-workflow.md"
    chars: 29794
    sha256: cd0bffb80859da65ce3d5f33214bc2a53e1fc4037d9cc5acda0133b182d9da97
    whole: true
filesRead:
  - "src/squadron/review/postable_review.py"
  - "src/squadron/review/saved_pr_review.py"
  - "src/squadron/recipes/comb_call.py"
  - "src/squadron/recipes/decisions.py"
  - "src/squadron/review/models.py"
  - "src/squadron/recipes/recipe_outcome.py"
  - "src/squadron/cli/commands/review_pr.py"
  - "src/squadron/cli/commands/review_pr_from.py"
  - "src/squadron/cli/commands/review_pr_post.py"
  - "src/squadron/codehost/worktree.py"
  - "src/squadron/recipes/stage_config.py"
  - "src/squadron/recipes/model_ref.py"
  - "src/squadron/config/keys.py"
  - "src/squadron/review/pr_comment.py"
  - "tests/codehost/test_import_boundaries.py"
  - "src/squadron/data/recipes/haiku-line-pass.yaml"
  - "project-documents/user/reference/review-recall-results/20261122-martian/RESULTS.md"
  - "project-documents/user/reference/review-recall-results/20261122-martian/comb.py"
  - "src/squadron/review/review_client.py"
  - "src/squadron/config/manager.py"
  - "src/squadron/data/templates/comb.yaml"
  - "src/squadron/review/coverage.py"
  - "project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md"
  - "tests/cli/test_command_surface.py"
  - "project-documents/user/architecture/380-slices.pull-request-workflow.md"
  - "src/squadron/review/reviews_dir.py"
searches:
  - "list_files project-documents/user/slices/{380,387,389,430,953}* in ."
  - "list_files project-documents/user/architecture/380* in ."
  - "grep def (drop_findings|post_review|call_comb|parse_decisions|recall_findings|stage_model|judged_findings|builtin_template|check_model_ref|check_verifier)|class (PostableReview|ScratchWorktree|StructuredFinding|RunCost|ReviewCall|StageModel)\\b|SCORED_SEVERITIES\\s*= in src/squadron"
  - "grep def verdict_from_severities in src/squadron/review"
  - "grep class CliPersist|def run\\(|paths|def _resolve_save_outcome|class SaveOutcome|NOT_PERSISTABLE|NO_SAVE in src/squadron/cli"
  - "list_files src/squadron/recipes/model_ref*.py in ."
  - "grep judge_model|call_timeout_s|external_reviews_dir|pr_judge|BENCHMARK_JUDGE|REVIEW_PR in src/squadron/config"
  - "grep REVIEW_CALL_TIMEOUT_KEY|BENCHMARK_JUDGE_MODEL_KEY|REVIEW_EXTERNAL|CONFIG_KEYS\\b in src/squadron/config"
  - "grep (?m)^#{2,4} D(5|14|6|2|3)\\b.*$|Posted \\{|_Posted|hidden|count line|Threads: in project-documents/user/slices/387-slice.inline-review-threads-on-the-pr.md"
  - "grep (?m)^#{2,4} D\\d+\\b.*$|fail|sol-r|verifier chain|DROP in project-documents/user/slices/953-slice.a-verifier-decides-which-code-findings-gate.md"
  - "grep _Posted|counts_text|Posted \\{|hidden|unthreaded in src/squadron"
  - "list_files project-documents/user/reference/review-recall-results/**/* in ."
  - "list_files {data/recipes/haiku-line-pass-verified.yaml,src/squadron/data/recipes/haiku-line-pass-verified.yaml,tests/codehost/test_import_boundaries.py,docs/COMMANDS.md,docs/PR-MARKERS.md,commands/sq/review.md,CHANGELOG.md,README.md} in ."
  - "grep def json_fields|def run_cost|class RunCost in src/squadron/review/run_cost.py"
  - "list_files project-documents/user/reference/review-recall-results/{20261122-martian/*,ANSWERS.yaml,RESULTS.md} in ."
  - "grep \\[(sol-r|haiku-line-pass|opus-5-5|opus-high|sol-luna|haiku-xhigh)\\]|^(sol-r|haiku-line-pass)\\b|tool_use\\s*=\\s*false in src/squadron/data"
  - "grep -gate\\.|-judge\\.|\\*-review\\.\\*|-review\\.\\* in src/squadron"
  - "grep 169|sol-r alone|disputed 51|45 of|37 false|removed in project-documents/user/reference/review-recall-results/RESULTS.md"
  - "grep sol-r|haiku-line-pass|opus-5-5 in src/squadron/data"
  - "list_files src/squadron/data/templates/comb.yaml in ."
  - "grep -judge\\.|judge\\.code|\"-judge\" in src/squadron"
  - "grep .{0,160}(169|sol-r alone|disputed 51|45 of 169|37 false).{0,160} in project-documents/user/reference/review-recall-results/RESULTS.md"
  - "grep sol-r|haiku-line-pass in src/squadron/data/models.toml"
  - "grep def resolve_model_alias|def require_known_model|raise UnknownModelAliasError|return .*None in src/squadron/models/aliases.py"
  - "grep 2026-12-14|12-14|opus-5-5|claude-opus-5-5|haiku-line-pass in project-documents/user/reference"
  - "grep private in src/squadron/models/aliases.py"
  - "grep 12-14|sol-r alone|disputed 51|45 of 169|169 concerns|37 false|false flags in project-documents/user/reference/review-recall-results/20261122-martian/RESULTS.md"
  - "grep (?s)private.{0,200} in src/squadron/models/aliases.py"
  - "grep async def run_review_with_profile|def run_review_with_profile|convention_root|setting_sources_override|allowed_tools:|model_allows_tools:|max_output_tokens:|alias: in src/squadron/review"
  - "grep COMB_TEMPLATE|CONCERN|FAIL|cwd|claude-sonnet-4\\.5|sandbox in project-documents/user/reference/review-recall-results/20261122-martian/comb.py"
  - "grep class ProviderError|class ProcessTimedOutError|class WorktreeError|class WorktreeCreationError in src"
  - "grep DECISION\\s*=|CATEGORIES\\s*=|first_path\\s*= in project-documents/user/reference/review-recall-results/20261122-martian/comb.py"
  - "grep allowed_tools|tools|max_output|^name:|^inputs|cwd in src/squadron/data/templates/comb.yaml"
  - "grep allowed_tools (is None|or)|template\\.allowed_tools|if allowed_tools is None in src/squadron/review"
  - "grep 389|[Jj]udge PR|untrue|opt-in|second model call in project-documents/user/architecture/380-slices.pull-request-workflow.md"
  - "grep def impose_diff_coverage|def impose_output_coverage|IMPOSED|verdict = Verdict\\.(CONCERNS|UNKNOWN|FAIL) in src/squadron/review"
  - "grep impose_diff_coverage\\(|impose_output_coverage\\( in src/squadron"
  - "grep project.*Option|\"--project\"|--project in src/squadron/cli/commands"
  - "grep reviews_dir\\)?\\.(glob|iterdir|rglob)\\(|reviews_dir\\.glob\\(\\\"\\*\\\"|glob\\(\\\"\\*\\.json\\\"\\)|glob\\(\\\"\\*\\.md\\\"\\) in src/squadron"
  - "grep CONFIG_KEYS|COMMANDS\\.md|commands/sq|README in tests"
  - "grep def test_|len\\(CONFIG_KEYS\\)|default is None|default=None|\\.default|startswith\\(\"review\\.|description in tests/config/test_keys.py"
  - "grep review pr|\"--post\"|--from|--drop in tests/cli"
  - "grep review|--post|--drop|option in tests/cli/test_command_surface.py"
  - "grep COVERAGE_TITLE\\s*=|COVERAGE_CATEGORY\\s*=|OUTPUT_COVERAGE_TITLE\\s*= in src/squadron/review"
  - "grep claude-sonnet-4\\.5|OPENROUTER|martian-20261122|sandbox in project-documents/user/reference/review-recall-results/20261122-martian/judge.sh"
  - "grep repository_scoped|def resolve_reviews_dir|external_reviews_dir|reviews/ in src/squadron/review/reviews_dir.py"
  - "list_files /Users/manta/.config/squadron/martian-20261122/* in ."
sectionsInDocument: 39
sectionsCovered: 37
sectionsNotCovered:
  - "Technical Decisions"
  - "Implementation Details"
effort: xhigh
turns: 74
promptTokens: 4675941
cachedTokens: 4448261
cacheWriteTokens: 227620
completionTokens: 159843
durationSeconds: 686.0
costUsd: 0.713242
costBasis: provider
runId: run-20261223-p4-bb6ce1d2
squadronVersion: 0.26.0
findings:
  - id: F001
    severity: fail
    category: flow-ordering
    summary: "Tool-enabled new review saves only after the judge, so a judge failure loses the review"
    location: "src/squadron/cli/commands/review_pr.py:475-493"
  - id: F002
    severity: fail
    category: verdict-integrity
    summary: "The judge is asked to rule on squadron's own coverage cap; a DROP turns CONCERNS into PASS"
    location: "src/squadron/review/coverage.py:103-112"
  - id: F003
    severity: concern
    category: measurement-validity
    summary: "D10 measures the harness's call and parser, not the shipped judge"
    location: "project-documents/user/reference/review-recall-results/20261122-martian/comb.py:38-39"
  - id: F004
    severity: concern
    category: measurement-validity
    summary: "The judge's findings input is not the measured format"
    location: "src/squadron/review/models.py:578"
  - id: F005
    severity: concern
    category: state-and-sequencing
    summary: "D7 says the record is written first so no drop reaches the PR without it, but a record-write failure lets the post go ahead"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:308-309"
  - id: F006
    severity: concern
    category: verdict-integrity
    summary: "The exit code reports the unjudged verdict while the post reports the judged one"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:279-280"
  - id: F007
    severity: concern
    category: security
    summary: "PR-controlled text reaches the judge unfenced, and the risk bound misses silent suppression"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:558-561"
  - id: F008
    severity: concern
    category: verification
    summary: "The import-boundary success criterion has no check behind it"
    location: "tests/codehost/test_import_boundaries.py:77-100"
  - id: F009
    severity: concern
    category: state-and-sequencing
    summary: "\"In no thread\" cannot hold when an earlier post made a thread, and re-judging overwrites the record"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:407-409"
  - id: F010
    severity: concern
    category: nfr-restatement
    summary: "The judge's worktree is not held to the architecture's worktree invariants in this design"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:199-203"
  - id: F011
    severity: concern
    category: design-accuracy
    summary: "\"One judge per repository\" does not match what `sq config set` writes"
    location: "src/squadron/config/manager.py:192"
  - id: F012
    severity: concern
    category: scope
    summary: "The drop rule is wider than the architecture's \"finds it untrue\""
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:178-180"
    conflictsWith: "project-documents/user/architecture/380-arch.pull-request-workflow.md"
  - id: F013
    severity: concern
    category: proportionality
    summary: "Proportionality: the same behavior is stated three times"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:450-519"
  - id: F014
    severity: note
    category: refactor-scope
    summary: "`model_ref`'s shared check cannot keep the verifier messages as written"
    location: "src/squadron/recipes/model_ref.py:154-171"
  - id: F015
    severity: note
    category: failure-handling
    summary: "A partly judged post posts the findings the judge did not answer"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:246-247"
  - id: F016
    severity: note
    category: architecture-alignment
    summary: "The comment and the saved review now differ on purpose"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:231-232"
  - id: F017
    severity: note
    category: failure-handling
    summary: "Worktree failures in `run_judge` have no named error type"
    location: "src/squadron/codehost/worktree.py:46"
  - id: F018
    severity: note
    category: design-accuracy
    summary: "The cross-reference for the count line is wrong"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:79"
  - id: F019
    severity: note
    category: design-accuracy
    summary: "Walkthrough and D7 filenames hold only for a repository-scoped reviews directory"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:472"
  - id: F020
    severity: note
    category: design-accuracy
    summary: "`--no-tools` passes no convention root to the review"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:205-206"
  - id: F021
    severity: note
    category: design-accuracy
    summary: "`haiku-line-pass` is a recipe, not a model"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:353-354"
  - id: F022
    severity: note
    category: design-accuracy
    summary: "Cost wording differs between D8 and the test cases"
    location: "project-documents/user/slices/389-slice.judge-pr-findings-before-posting.md:328-329"
---

# Review: slice — slice 389

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] Tool-enabled new review saves only after the judge, so a judge failure loses the review

D6 says a new review "is still saved first, as without `--judge`" (design line 242), and a test expects "the review is saved, exit 1" (line 546). The data flow puts `run_judge` before the save (lines 134-135). In the code, `_run` executes inside the `ExitStack` (475-482), and `persist.run(result)` (493) runs after the worktree is removed. A `JudgeError` raised inside the block skips line 493, so a paid-for review is not saved. The `--no-tools` flow (design line 136, code line 467, no stack) saves first, so the two paths would disagree. Fix: save before `run_judge` on both paths. Without `--judge` the order must stay as it is.

### [FAIL] The judge is asked to rule on squadron's own coverage cap; a DROP turns CONCERNS into PASS

`impose_diff_coverage` and `impose_output_coverage` prepend a synthetic CONCERN finding (`COVERAGE_TITLE`, category `review-coverage`, `location=None`), set the verdict to CONCERNS, and set `verdict_source` to IMPOSED (lines 110-112, and 136-138 for output). `review_client.py:456-458` applies both to every review. `judged_findings` (design line 102) selects every CONCERN and FAIL, so this finding goes to the judge. Its claim is about how much of the diff was read, not about code, so the comb's DROP rules ("not a behavior defect", "the claim is wrong") will likely drop it. `drop_findings` then recomputes the verdict from what remains (`saved_pr_review.py:158`), and the judged post says PASS. The saved review still says CONCERNS, and no test covers this. Fix: exclude findings in category `review-coverage` from `judged_findings` and keep them in the post. Add a test where a judge DROP for them leaves the posted verdict at CONCERNS.

### [CONCERN] D10 measures the harness's call and parser, not the shipped judge

Design lines 349-351 say `comb.py` "already does what this judge does" and that the measurement "uses it". `comb.py:38-39` calls `run_review_with_profile` with `profile`, `model`, `effort` and `alias` only. It omits `max_output_tokens` (production passes `model.max_output_tokens`, `comb_call.py:84`), `model_allows_tools`, `convention_root`, and `setting_sources_override=[]`, which D4 requires. Its parser is a `DECISION` regex applied with `search()` anywhere in a line (`comb.py:15, 42-43`). Production `parse_decisions` (`decisions.py:58-94`) requires the id at line start followed by a verdict word. Tools do match, since `review_client.py:208` uses the template's tools when none are passed. For an OpenRouter alias some of these differences may have no effect, but the design does not show that. Fix: run D10 through the shipped path (`sq benchmark recall _stage` calls `run_comb_stage`, per `comb_call.py:4-6`), or list each difference and why it does not change the numbers.

### [CONCERN] The judge's findings input is not the measured format

The design says `judge_review` "converts" findings (line 103), that `recall_findings` takes a `StructuredFinding` with "summary as the title" (lines 110-111), and that the judge sees "the comb's measured format" (lines 558-561). But `structured_findings` writes severity lower-case (`models.py:578`) and location as `f.location or f.file_ref` (`models.py:581`). `recall_findings` reads `finding.severity.value`, which is upper-case (`recipe_outcome.py:222`). The measured prompt came from the review JSON (`comb.py:27, 32`): upper-case severity, and location without the `file_ref` fallback. So production would render `[concern]` where the measured prompt had `[CONCERN]`, and some locations would differ. D2's "byte for byte" covers only the template. Fix: specify that the converter takes the severity from `Severity` and the location from the saved field, and add a test that renders the same findings `comb.py` renders and compares them.

### [CONCERN] D7 says the record is written first so no drop reaches the PR without it, but a record-write failure lets the post go ahead

D7 (lines 308-309) says the record "is written first, so that no drop reaches the PR without it". D6 (lines 274-277) says that when the record cannot be written, "the post goes ahead". Both cannot hold. The architecture says posting does not gate on a save (380-arch lines 195-199), so correct D7: the record is best-effort and the stderr lines are then the only account.

### [CONCERN] The exit code reports the unjudged verdict while the post reports the judged one

D6 (lines 279-280) makes a judged new review exit with "the review's own verdict code". D5 (line 226) makes the posted summary's verdict the most-severe-wins verdict over what remains. So a judged post can show PASS and exit non-zero. `review_pr.py:509` calls `_exit_on(result.verdict, outcome)` on the unjudged result, and CI or 388 would act on that exit code. Choose one verdict per invocation and say which one gates, or state explicitly that the exit code reports the review while the post reports the judge.

### [CONCERN] PR-controlled text reaches the judge unfenced, and the risk bound misses silent suppression

The judge's inputs are the changed-file list (line 144) and the findings text (line 143), both unfenced. File names and findings quoting PR code are PR-controlled. The architecture's containment rule for PR-provided text is one fenced block with a fence longer than any run inside it (380-arch lines 280-289). The comb template places both values raw (`comb.yaml:62-68`). The risk text (lines 560-561) says steering "can only change KEEP and DROP answers", but a DROP is the harm: a PR can hide a real finding. D5's count line (line 227) shows how many were left out, but not which or why, and D5 says the PR does not say a judge dropped anything (lines 231-232). Fix: fence the two values inside the `changed` and `findings` inputs, which keeps the template byte-identical. State in the risks that steering hides findings, and name the record and the count line as the only trace.

### [CONCERN] The import-boundary success criterion has no check behind it

Design lines 439-440 say `recipes/pr_judge.py` imports nothing from `codehost`, `typer` or `cli`, and that `test_import_boundaries.py` "passes unchanged". That test walks only `codehost/` (line 77) and `review/` (line 87). `recipes/` and `cli/` are never walked, so a `codehost` or `cli` import in `recipes/pr_judge.py` would pass. Fix: add a test that parses `recipes/pr_judge.py` and forbids `squadron.codehost`, `squadron.cli` and `typer`.

### [CONCERN] "In no thread" cannot hold when an earlier post made a thread, and re-judging overwrites the record

Criterion 407-409 says a DROP finding is "in no thread". The Excluded list (lines 80-81) says squadron never closes an existing thread. So if an earlier post opened a thread for a finding that a later judge drops, the thread stays and the criterion is false. Line 310 says re-judging overwrites the record, so the earlier KEEP is also lost. Walkthrough step 7 ("nowhere on the PR") fails in this sequence, and no one has a record of what the earlier post did. Fix: narrow the criterion to "the post opens no thread for it". Have the post name threads already on the PR for dropped findings, as 387 D6 counts "already on the pull request". Keep earlier records, for example under a per-run name, instead of overwriting.

### [CONCERN] The judge's worktree is not held to the architecture's worktree invariants in this design

Lines 199-203 have `run_judge` create a scratch worktree for `--from` and `--no-tools`. The architecture sets invariants for every such worktree: one per invocation, orphan sweep before creation, every git call under the git timeout, submodules initialized or failed by name, and a removal failure that names the path (380-arch lines 233-245). The slice touches this path and does not restate them. `ScratchWorktree` (`codehost/worktree.py:234-335`) already implements them, so this is a gap in the design, not in the code. Add a line saying `run_judge` uses `ScratchWorktree` unchanged, and restate the timeout and removal rules.

### [CONCERN] "One judge per repository" does not match what `sq config set` writes

Design lines 166-167 reject `--judge-model` because `sq config set` already gives "one judge per repository". `set_config` writes the user file unless `project=True` (`manager.py:192`), and `--project` is an option (`cli/commands/config.py:39`). The API contract (line 369) and walkthrough step 2 (line 466) use the default, so the key applies to every repository for that user. Show `--project` in both if per-repository is the goal, or drop the claim.

### [CONCERN] The drop rule is wider than the architecture's "finds it untrue"

The architecture says the judge "drops findings it finds untrue" (380-arch lines 365-367). The comb also drops true findings that are not behavior defects: style, naming, comments, missing tests, structure (`comb.yaml:24-27`). The plan entry names the shipped comb (380-slices lines 305-308), so the design follows the plan, and the architecture's sentence is narrower. Either the architecture wording is corrected, or the judge needs a different prompt. D2 rejects a new prompt, and bringing the design in line with "untrue" would change this slice's scope.

### [CONCERN] Proportionality: the same behavior is stated three times

Success criteria (lines 403-448), the Verification Walkthrough (450-519) and Test Cases (521-547) describe the same behavior. D6's table appears again in criteria 418-421 and test lines 528-547. Named cuts: (a) walkthrough steps 1, 2, 3 and 9 repeat refusal and config criteria, so keep steps 4-7 as the one live run; (b) criteria 418-421 and 427-429 duplicate the test cases, so keep one list; (c) `JudgeRecord` (line 107) has one stated use, the read-back test at line 443, so a plain dict written against the schema would do.

### [NOTE] `model_ref`'s shared check cannot keep the verifier messages as written

Both checks raise through `_refuse(recipe, ...)` (`model_ref.py:104-105, 154-171`), which needs a `Recipe`. The design's shared function takes "a role name and an alias" (line 113) and says the verifier refusal "keeps its messages". The shared function must return the message without the recipe prefix, and the verifier path must add `recipe '<name>':`. Say so.

### [NOTE] A partly judged post posts the findings the judge did not answer

D6 rejects posting unjudged findings because "a judge outage would then put every false finding on every PR". D5 (line 222) posts any finding with no decision line when another finding got one, so a judge that answers half the findings posts the other half unjudged. The plan says a finding the judge does not mention is kept (380-slices lines 309-310), so this matches the plan. D6 should say partial coverage is accepted, and that the count appears on stderr and in the record.

### [NOTE] The comment and the saved review now differ on purpose

The architecture says the comment and the artifact are drawn from the same findings so that they "cannot disagree" (380-arch lines 195-199). A judged post differs on purpose, as 387 D14 already does with `--drop`. Name it as an exception, and point to the record as the reconciliation.

### [NOTE] Worktree failures in `run_judge` have no named error type

Line 267 says "Worktree cannot be created → no judge call", with no error type and no exit path. `ScratchWorktree` raises `WorktreeError`, a `CodeHostError` subclass (`worktree.py:46`). `review_pr_from.py` catches `CodeHostError` only around the resolve step, so an uncaught `WorktreeError` from `run_judge` would produce a traceback. Say that `run_judge` maps it to `JudgeError`.

### [NOTE] The cross-reference for the count line is wrong

Line 79 says the count line is "387's (D5)". In 387, D5 is "The finding id" (`387…md:306`). The count line is in D14 (`387…md:459`). Correct the reference.

### [NOTE] Walkthrough and D7 filenames hold only for a repository-scoped reviews directory

Step 3 expects `pr-<n>-review.code.json`, and D7 uses `pr-42-review.code.md`. `PrTarget.filename_stem` appends `.{owner}-{repo}` when the directory is not repository-scoped (`review_pr.py:169-171`). Only the project and built-in directories are scoped (`reviews_dir.py:46-60`), so `--reviews-dir` and `review.external_reviews_dir` get the suffix. The record-name rule still works, but the examples and checks should name the directory they assume.

### [NOTE] `--no-tools` passes no convention root to the review

Lines 205-206 say the judge's convention root and `setting_sources_override` are "the two arguments `review_pr` passes for the review itself". On the tool-enabled path that is true (`review_pr.py:457-458`). On `--no-tools`, `review_pr` passes `convention_root=None` (`review_pr.py:467`). The judge still needs the checkout, so the sentence is right about the judge and wrong about the review.

### [NOTE] `haiku-line-pass` is a recipe, not a model

`haiku-line-pass` is a recipe with reviewers `haiku-xhigh` and `haiku`, a dedupe stage and `keep_categories` (`src/squadron/data/recipes/haiku-line-pass.yaml:1-7`). D10 calls it "the shipped pipelines' code review model" and "one run of `haiku-line-pass`". Say that the measurement runs the recipe, and say which harness entry it matches.

### [NOTE] Cost wording differs between D8 and the test cases

D8 says the cost "reads `not reported`" when unknown. The test case at line 537 says the line reads `cost not reported`. Pick one string.

### Run Digest

- Response length: 28676 chars
- Response is newline-free: no
- Tool calls made: 73
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 74
- Tokens — prompt / cached / cache write / completion / reasoning: 4675941 / 4448261 / 227620 / 159843 / not computed
- Duration: 686.0 s
- Cost: $0.71 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 22
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 22
- Finding-shaped matches — surviving validation: 22
