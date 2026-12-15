---
docType: review
layer: project
reviewType: tasks
slice: review-precision-from-what-happened-to-each-finding
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/tasks/955-tasks.review-precision-from-what-happened-to-each-finding.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261214
dateUpdated: 20261214
reviewedSha: eb7a51aa62294c885b4d405c4f07cad87c81e759
reviewedBlob: 846de5c0cce94c93463aa60615c68b7643367a8e
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 102
injected:
  - key: input
    path: "project-documents/user/tasks/955-tasks.review-precision-from-what-happened-to-each-finding.md"
    chars: 30397
    sha256: e2ffa59d429d04d0dfc08dc4636a1d1b7660533bf0a31d541490c8fd0e44418f
    whole: true
  - key: against
    path: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md"
    chars: 29744
    sha256: 08b2add39c9c189d233b4dde8e4b1087c9ffcce52435a94d441be877ee5efd3c
    whole: true
filesRead:
  - "src/squadron/pipeline/actions/dispatch.py"
  - "tests/pipeline/actions/test_dispatch.py"
  - "tests/pipeline/actions/test_dispatch_revise_embed.py"
  - "tests/pipeline/actions/test_dispatch_prompt_identity.py"
  - "tests/pipeline/actions/test_dispatch_ruling.py"
  - "src/squadron/review/models.py"
  - "src/squadron/recipes/recipe_outcome.py"
  - "src/squadron/recipes/recipe_merge.py"
  - "src/squadron/pipeline/actions/review_outputs.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/pipeline/actions/review_fold.py"
  - "src/squadron/pipeline/resolver.py"
  - "src/squadron/pipeline/run_services.py"
  - "src/squadron/pipeline/models.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/metrology/models.py"
  - "src/squadron/metrology/store.py"
  - "src/squadron/recipes/recipe_record.py"
  - "tests/recipes/test_recipe_review.py"
  - "src/squadron/cli/commands/stats.py"
  - "tests/cli/test_install_commands.py"
  - "project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "src/squadron/review/parsers.py"
  - "src/squadron/review/addressed/verification.py"
  - "src/squadron/review/addressed/screens.py"
  - "src/squadron/pipeline/guarded_commit.py"
  - "src/squadron/pipeline/head_stamp.py"
  - "src/squadron/data/pipelines/fix-reviewed.yaml"
  - "src/squadron/data/pipelines/P6.yaml"
  - "src/squadron/metrology/identity.py"
  - "src/squadron/metrology/errors.py"
  - ".venv/bin/sq"
  - ".venv/lib/python3.13/site-packages/_editable_impl_squadron_ai.pth"
  - "src/squadron/cli/commands/run.py"
searches:
  - "grep _diff_touches|def location_path|def compute_diff_since|class RoundDiff|def read_head|def changed_paths|^REVIEWS_DIR|class RunServices|class ActionContext|def fold_review_parts|def _part_result|def latest_review|def review_input_files|def review_files|FINDING_INPUT_FILE =|class MetrologyIdentityError\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep _diff_touches|diff_touches in /Users/manta/source/repos/manta/squadron"
  - "grep RunServices\\(|ActionContext\\(|RecipeReviewInfo\\( in /Users/manta/source/repos/manta/squadron"
  - "grep def _findings_block|REVISE_GUIDANCE|def _resolve_feedback_prompt|def _resolve_prompt_from_prior_review|in place|def _dispatch\\b|feedback|def test_single_file_prompt_is_unchanged|def test_multi_file_prompt_lists_every_file_and_tags_findings|def test_fallback_path_appends_revise_guidance|_findings_blo\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep _findings_block|_resolve_feedback_prompt|REVISE_GUIDANCE|_resolve_prompt_from_prior_review in /Users/manta/source/repos/manta/squadron"
  - "grep class RecipeReviewInfo|class ReviewResult|class Severity|def to_dict|finding_reviewers|class ReviewerOutcome|class ResolvedModel|alias: str|class RecipeRef in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep - \\[(concern|fail|note)\\]|Address the following findings|Finding \\d+ \\[|found no actionable|prompt_hash|sha256.*prompt|REVISE_GUIDANCE in /Users/manta/source/repos/manta/squadron/tests"
  - "grep Address the following findings|REVISE_GUIDANCE|_findings_block|Revise `|in place; do not create in /Users/manta/source/repos/manta/squadron/src"
  - "grep Address the following findings|\\[concern\\]|\\[fail\\]|\\[note\\]|\\[NOTE\\]|\\[CONCERN\\]|\\[FAIL\\] in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def merge_recipe|_kept|merged_findings|def _|dedupe|reviewer in /Users/manta/source/repos/manta/squadron/src/squadron/recipes/recipe_merge.py"
  - "grep fold_review_parts|def _review\\b|async def _review|def _part_result|result.recipe|recipe_sink|_kept_gate|task_gate|return fold|return await|return self|metadata\\[|\"template\"|metadata= in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep def _gated_parts|async def _gated_parts|def _gate_part|_gate_result|metadata|template in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep structured_findings|def recipe|recipe: RecipeReviewInfo|    recipe:|findings: list\\[ReviewFinding\\] in /Users/manta/source/repos/manta/squadron/src/squadron/review/models.py"
  - "grep recipe_sink|sink_of|RunServices|def run_pipeline|ActionContext\\(|PostActionContext\\(|POST_ACTION|post_action|cost_cap|CostCap|cost-cap|def _run_step|def _execute|feedback|dispatch-artifact in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep RunServices|run_services import|outcome_store|recipe_sink= in /Users/manta/source/repos/manta/squadron"
  - "grep AGENT_QUESTION_KEY|awaits_human|AGENT_REPLY_KEY|\"response\"|RESPONSE|success=False|question in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep awaits_human in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep RECORD_TYPE_|class MetrologyRecord|model_config|extra=|schema_version|recipe_review|def write_record|def load_record|def iter_records|def list_|FileNotFoundError|def _path|def record_path|class MetrologyStore\\b|class MetrologyStore\\( in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep def |class |FileNotFoundError|raise  in /Users/manta/source/repos/manta/squadron/src/squadron/metrology/store.py"
  - "grep _row_cells|recipe_hash|\\[:8\\]|\\[:8\\]|list_recipe_reviews|iter_records|record_type|def  in /Users/manta/source/repos/manta/squadron/src/squadron/benchmark/recall/real_work.py"
  - "grep def list_recipe_reviews|def list_recall|record_type == RECORD_TYPE_RECIPE_REVIEW|RECORD_TYPE_RECIPE_REVIEW|\\.iter_records\\(\\) in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep iter_records\\(\\)|_iter_records\\(\\) in /Users/manta/source/repos/manta/squadron"
  - "grep record_type|raise MetrologyStoreError|len\\(list\\(|count_samples|== 1|\\(\\(_, |\\(\\(record_id,  in /Users/manta/source/repos/manta/squadron/src/squadron/metrology"
  - "grep review_app|stats_app|add_typer|^from squadron.cli.commands.review|^from squadron.cli.commands.stats|def _parse_since|since|YYYYMMDD|derive_project_id|resolve_store_dir|metrology_recipe_sink in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep monitor in /Users/manta/source/repos/manta/squadron/tests/cli/test_install_commands.py"
  - "list_files **/{monitor.md,SKILL.md} in /Users/manta/source/repos/manta/squadron"
  - "grep ^## \\[Unreleased\\]|^### Added|^\\| `feedback`|feedback|^## review|^### review|^## stats|^### stats|stats outcomes|^## `?sq review|^### `?sq review in /Users/manta/source/repos/manta/squadron"
  - "grep ^4[78]\\.|955|review-precision|^\\| 4[78] |^48\\b in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/900-slices.maintenance-and-refactoring.md"
  - "grep feedback|^## |^### |review outcome|stats in /Users/manta/source/repos/manta/squadron/docs"
  - "list_files tests/{recipes/test_recipe_merge.py,recipes/support.py,recipes/test_identity_pins.py,pipeline/actions/test_review_recipe.py,pipeline/actions/test_review_action_single_file.py,benchmark/recall/test_recall_store.py,benchmark/recall/test_real_work.py,pipeline/test_loop_collapse_executor.py,cli/test_sta\u2026 in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/{review/outcomes/**,pipeline/actions/review_outcomes.py,metrology/review_outcome_models.py,cli/commands/review_outcome.py,stats/outcome_report.py,review/addressed/verification.py,review/parsers.py,pipeline/guarded_commit.py} in /Users/manta/source/repos/manta/squadron"
  - "grep Severity\\(|severity.*\\.upper\\(\\)|\\.upper\\(\\).*severity|def .*severity in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep feedback: review in /Users/manta/source/repos/manta/squadron/src/squadron/data"
  - "grep existing|SKIPPED_ARTIFACT_EXISTS|def _kept_outputs in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep resolve|_execute_step_once\\(|_execute_step\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep metadata ==|metadata\\)\\.to_equal|== \\{|findings ==|\\.findings\\[0\\] ==|assert .*metadata\\b.*==|model_dump|to_dict\\(\\) ==|sorted\\(.*metadata in /Users/manta/source/repos/manta/squadron/tests/pipeline/actions"
  - "grep recipe_review|RecipeReviewInfo|finding_reviewers|\\.recipe\\b|recipe\\.to_dict|asdict|__dict__ in /Users/manta/source/repos/manta/squadron/tests"
  - "grep single_file_tasks_review|snapshots/|\\.md\"\\)\\.read_text|SNAPSHOT in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \\[concern\\]|\\[fail\\]|\\[note\\]|Address the following|Revise `|in place; do not in /Users/manta/source/repos/manta/squadron/tests"
  - "grep f\"- \\[|\"- \\[\\{|\\[\\{severity\\}\\]|\\[\\{sev|override_instructions= in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files .venv/lib/python3.13/site-packages/{*squadron*.pth,__editable__*squadron*,squadron-*.dist-info/RECORD,squadron-*.dist-info/direct_url.json} in /Users/manta/source/repos/manta/squadron"
  - "list_files .venv/lib/python3.13/site-packages/squadron/*.py in /Users/manta/source/repos/manta/squadron"
  - "grep ^def run\\(|@app\\.command\\(\\\"run\\\"|typer\\.Argument|typer\\.Option\\(\\s*None,\\s*\\\"--max-cost|--max-cost|--param in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep def _target_params|target is not None|target_param|def _apply_target|\"slice\"|\"issue\"|positional in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep \\.config|squadron/runs|def default_runs_dir|def _default_runs|RUNS_DIR|runs_dir\\s*=|\"runs\" in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep \\\"outputs\\\"|outputs=|def _runs_dir|runs_dir\\(|\\.json\"|\"runs\" in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep collapse in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep \"review\"|ActionType.REVIEW|review_action|ReviewAction in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps"
  - "grep list_recipe_reviews|build_rows\\(|real_work|real-work in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep class RecipeRef|    recipe: Recipe|class _AliasModel|HOME|monkeypatch.setenv\\(\"HOME\"|expanduser in /Users/manta/source/repos/manta/squadron"
  - "grep COMMANDS\\.md|PIPELINES\\.md|CHANGELOG|docs/ in /Users/manta/source/repos/manta/squadron/tests"
  - "grep model_fields|fields\\((ActionContext|RunServices|RecipeReviewInfo|MetrologyRecord)\\)|__dataclass_fields__|RECORD_TYPE_\\w+\\)\\s*in|registered_commands|registered_groups|list_commands|\"stats\", \"|sorted\\(.*commands|--help.*== in /Users/manta/source/repos/manta/squadron/tests"
  - "grep class ActionResult|    findings:|    metadata:|    outputs:|    verdict:|    success:|awaits_human in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/models.py"
  - "grep _LOCATION_PATH_RE\\s*=|UNVERIFIED_LOCATION\\s*= in /Users/manta/source/repos/manta/squadron/src/squadron/review/parsers.py"
sectionsInDocument: 33
sectionsCovered: 33
effort: xhigh
turns: 103
promptTokens: 10401787
cachedTokens: 10106026
cacheWriteTokens: 295649
completionTokens: 167416
durationSeconds: 747.7
costUsd: 1.070306
costBasis: provider
runId: run-20261215-p5-80da40a2
squadronVersion: 0.25.13
findings:
  - id: F001
    severity: concern
    category: spec-gap
    summary: "Task 10 leaves open what the record id hashes, and what a recipe finding gets when its reviewers are missing"
    location: "project-documents/user/tasks/955-tasks.review-precision-from-what-happened-to-each-finding.md:162"
  - id: F002
    severity: concern
    category: error-handling
    summary: "Task 13 does not say what happens when the metadata names a record that `load` cannot find"
    location: "project-documents/user/tasks/955-tasks.review-precision-from-what-happened-to-each-finding.md:196"
  - id: F003
    severity: concern
    category: spec-gap
    summary: "Task 13 omits the WARNING for a failed diff, which Task 14 and the design require"
    location: "project-documents/user/tasks/955-tasks.review-precision-from-what-happened-to-each-finding.md:196"
  - id: F004
    severity: concern
    category: state
    summary: "A rerun with no answerable findings leaves the earlier record in place, and no command ends that state"
    location: "project-documents/user/tasks/955-tasks.review-precision-from-what-happened-to-each-finding.md:160"
  - id: F005
    severity: concern
    category: ambiguity
    summary: "Task 1 does not say how lowercase finding severities become `Severity` values"
    location: "project-documents/user/tasks/955-tasks.review-precision-from-what-happened-to-each-finding.md:64"
  - id: F006
    severity: concern
    category: parsing
    summary: "The answer-line rule accepts only an ASCII hyphen or colon, so valid replies with dash variants read as `unanswered`"
    location: "project-documents/user/tasks/955-tasks.review-precision-from-what-happened-to-each-finding.md:67"
  - id: F007
    severity: concern
    category: proportionality
    summary: "Task 13 combines four surfaces and three error policies at Effort 3; it should be split"
    location: "project-documents/user/tasks/955-tasks.review-precision-from-what-happened-to-each-finding.md:193"
  - id: F008
    severity: concern
    category: duplication
    summary: "Task 7's \"build it beside `_kept`\" invites a second traversal of the dedupe groups"
    location: "src/squadron/recipes/recipe_merge.py:92"
  - id: F009
    severity: concern
    category: spend
    summary: "Walkthrough step 5 runs a P4 design pass with no cost cap, on a slice the design does not name"
    location: "project-documents/user/tasks/955-tasks.review-precision-from-what-happened-to-each-finding.md:291"
  - id: F010
    severity: concern
    category: sequencing
    summary: "Walkthrough counts assume the scratch store holds only the records shown, but Task 15 plans reruns in that store"
    location: "project-documents/user/tasks/955-tasks.review-precision-from-what-happened-to-each-finding.md:290"
  - id: F011
    severity: note
    category: existing-code
    summary: "Task 5 says the outcome store opens \"on first use, as MetrologyStoreRecipeSink does\"; the sink opens on every write"
    location: "project-documents/user/tasks/955-tasks.review-precision-from-what-happened-to-each-finding.md:111"
  - id: F012
    severity: note
    category: parsing
    summary: "The whole-word rule reads `fixed-up` and `wrong2` as outcomes"
    location: "project-documents/user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md:156"
  - id: F013
    severity: note
    category: error-handling
    summary: "A feedback dispatch skipped by `existing: keep` logs a spurious WARNING from `record_answers`"
    location: "src/squadron/pipeline/actions/dispatch.py:476"
  - id: F014
    severity: note
    category: state
    summary: "A dispatch that fails, as opposed to pausing, leaves `fix_base` set, so the next dispatch measures from a stale start"
    location: "project-documents/user/tasks/955-tasks.review-precision-from-what-happened-to-each-finding.md:195"
  - id: F015
    severity: note
    category: verification
    summary: "The criterion \"no existing `## Resolution` section is read\" has no task that makes it true"
    location: "project-documents/user/tasks/955-tasks.review-precision-from-what-happened-to-each-finding.md:297"
  - id: F016
    severity: note
    category: duplication
    summary: "Task 19 should reuse the existing `--since` parser in `stats.py`"
    location: "src/squadron/cli/commands/stats.py:86"
  - id: F017
    severity: note
    category: docs
    summary: "Task 21 asks for a `stats outcomes` section, but `docs/COMMANDS.md` has no `## stats` heading"
    location: "project-documents/user/tasks/955-tasks.review-precision-from-what-happened-to-each-finding.md:283"
  - id: F018
    severity: note
    category: error-handling
    summary: "`show` and `set` make the path relative to the cwd without saying what happens outside it"
    location: "project-documents/user/tasks/955-tasks.review-precision-from-what-happened-to-each-finding.md:237"
  - id: F019
    severity: note
    category: proportionality
    summary: "Task 9 is plumbing with no test of its own and could fold into Task 10"
    location: "project-documents/user/tasks/955-tasks.review-precision-from-what-happened-to-each-finding.md:151"
  - id: F020
    severity: pass
    category: existing-tests
    summary: "The named dispatch prompt tests are the only existing pins that the labelled prompt breaks"
    location: "tests/pipeline/actions/test_dispatch.py:749"
  - id: F021
    severity: pass
    category: existing-tests
    summary: "Existing pins on review-action output and the `_diff_touches` rename are safe"
    location: "tests/pipeline/actions/test_review_action_single_file.py:111"
  - id: F022
    severity: pass
    category: state
    summary: "The new record type is invisible to existing readers, and the real-work report is covered"
    location: "src/squadron/metrology/store.py:339"
  - id: F023
    severity: pass
    category: existing-code
    summary: "Constructor and hook sites match Tasks 9, 13 and 14"
    location: "src/squadron/pipeline/executor.py:1232"
---

# Review: tasks — slice 955

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Task 10 leaves open what the record id hashes, and what a recipe finding gets when its reviewers are missing

Task 5 (line 109) defines `outcome_record_id(..., input_files)`, and design line 121 says the id hashes "the review's input files". Task 10 never names that source. Its record bullet (line 162) passes `review_files(result)`, a different list. The reader for the input files is `review_input_files(result)` (`src/squadron/pipeline/actions/review_outputs.py:83`). Hash the wrong list and a rerun no longer replaces its record, which breaks design line 121. Separately, line 161 uses `finding_reviewers(...)`, which returns `None` when the key is absent (Task 7, line 135). The task does not say what a recipe finding with no reviewers does. Per the general rules it should raise, not fall back to the alias.

### [CONCERN] Task 13 does not say what happens when the metadata names a record that `load` cannot find

`start_answer` and `record_answers` read the id from the review's metadata (line 194) and call `load`, which returns `None` for a missing file (Task 5, line 111). Line 198 covers only "no record id". An id with no file (store dir changed by a `--resume` from another checkout, or the file deleted) is unspecified. An implementer could raise `AttributeError` or skip silently. The rules require an explicit WARNING with nothing written, which is what design line 123 implies.

### [CONCERN] Task 13 omits the WARNING for a failed diff, which Task 14 and the design require

Task 13 logs a WARNING only for an unreadable HEAD. Design line 338 and Task 14 (line 209) also require a WARNING when `compute_diff_since` returns a `failed_command` (`src/squadron/review/addressed/screens.py:64`). As written, Task 14's test fails against Task 13's implementation.

### [CONCERN] A rerun with no answerable findings leaves the earlier record in place, and no command ends that state

`open_outcomes` does nothing when `answerable` is empty (line 160). Take a review step that saves its record and then fails on the cost cap, or is killed. `--resume` reruns it, and the rerun finds no CONCERN or FAIL. The old record stays, with `unanswered` findings that no longer match the review file. Nothing replaces or deletes it: `set` writes outcomes but cannot remove a record, and the report counts it. Design line 121 says a rerun "replaces its record and leaves no orphan", which this case violates. Either delete the id's record when the review has no answerable findings (`MetrologyStore.delete_record`, `src/squadron/metrology/store.py:481`, would need an `OutcomeStore.delete`), or name this case as accepted in the design.

### [CONCERN] Task 1 does not say how lowercase finding severities become `Severity` values

`answerable` must select CONCERN and FAIL, but finding dicts hold lowercase severities (Rules, line 49). `Severity` values are uppercase (`src/squadron/review/models.py:29`), so `Severity("concern")` raises `ValueError`. The repo already converts with `Severity(str(value).upper())` (`src/squadron/pipeline/parent_conflict.py:64`). Name that conversion in Task 1.

### [CONCERN] The answer-line rule accepts only an ASCII hyphen or colon, so valid replies with dash variants read as `unanswered`

Task 1 and design line 155 accept `:` or "a dash" after the number. An em dash (`—`), an en dash (`–`), or a space before the colon (`Finding 2 : fixed`) fails the rule. The line is then ignored, and the finding reads `unanswered` with no WARNING. The rules say to parse the semantic content and prefer lenient parsing. Name the accepted separators, allow whitespace before `:`, and add a Task 2 test for an em dash and for a space before the colon.

### [CONCERN] Task 13 combines four surfaces and three error policies at Effort 3; it should be split

One task covers `start_answer` (HEAD and cleanliness before the run), `record_answers` (parse, diff, `check_fixed`, write, clear, four WARNING cases), the dispatch hook (line 200), and the executor hook (line 201). Split it into 13a (`start_answer` and its dispatch hook) and 13b (`record_answers` and its executor hook). That also gives a commit point before the reply path is wired.

### [CONCERN] Task 7's "build it beside `_kept`" invites a second traversal of the dedupe groups

`_kept` decides which group members are emitted and which run represents each group (`representative`, `merge_group`, lines 92–113). Task 7 (line 134) asks for the reviewer tuples to be built "beside" `_kept` and `merged_findings` so that their order cannot drift. A parallel loop would repeat the group logic and can drift from it, which breaks the no-duplication rule. Make `_kept` return `(finding, reviewers)` pairs, and have `merged_findings` and `merge_recipe` (line 269) read both from that one traversal.

### [CONCERN] Walkthrough step 5 runs a P4 design pass with no cost cap, on a slice the design does not name

Task 15 caps its live run with `--max-cost 5` (line 223). Task 22's `sq run P4 954` (line 291) has none, so its spend has no enforced cap, which the rules require. Design line 316 asks for "a small slice". Slice 954 is Effort 4/5 in plan entry 47 (`project-documents/user/architecture/900-slices.maintenance-and-refactoring.md:522`). Add `--max-cost`, and either name a smaller slice or record why 954 is intended.

### [CONCERN] Walkthrough counts assume the scratch store holds only the records shown, but Task 15 plans reruns in that store

Task 15 may rerun `fix-reviewed` after planting a second defect (line 223) and again after a prompt fix (line 225). Task 22 then reuses that scratch repo (line 290). Each run adds records to the project's store, and `sq stats outcomes` has no run filter. Design line 304 expects "One record" for the fix step's review, and design line 315 expects the report total to equal the records shown in steps 2 and 4. Both fail once a second run exists. Have Task 22 use a fresh scratch repo, or name a filter, and say which.

### [NOTE] Task 5 says the outcome store opens "on first use, as MetrologyStoreRecipeSink does"; the sink opens on every write

`MetrologyStoreRecipeSink.write` calls `self._open_store()` on each call (`src/squadron/recipes/recipe_record.py:52-53`). Correct the reference. The WARNING path needs a failure to open to be raised per call, which the per-write behaviour gives.

### [NOTE] The whole-word rule reads `fixed-up` and `wrong2` as outcomes

The design counts an outcome when the next character "is not a letter". A hyphen, digit or underscore after the word passes, so `Finding 2: fixed-up the parser` reads as `fixed`. Task 2 (lines 73–75) does not test this boundary. Define the boundary as "not a letter or digit, and not joined to a word by a hyphen", or add a test and accept the result.

### [NOTE] A feedback dispatch skipped by `existing: keep` logs a spurious WARNING from `record_answers`

`_kept_outputs` returns success with no `response`. The executor hook (Task 13, line 201) runs `record_answers` for any successful feedback dispatch, so a skipped step warns "no reply". No shipped pipeline combines `feedback` with `existing: keep` (checked `src/squadron/data/pipelines/*.yaml`), so this is rare. Skip `record_answers` when the result carries `SKIPPED_KEY`.

### [NOTE] A dispatch that fails, as opposed to pausing, leaves `fix_base` set, so the next dispatch measures from a stale start

`fix_base` is cleared only in `record_answers` (line 196), which a failed dispatch never reaches. Keeping the base across a pause is correct (design line 166). For a failed attempt that is abandoned, the base stays until a later successful answer clears it, and that answer's `fixed` checks then cover changes made in between. The next successful answer ends the state, so it is not a dead end. Say in Task 13 whether a failed attempt keeps or drops the base, and test it.

### [NOTE] The criterion "no existing `## Resolution` section is read" has no task that makes it true

Design line 276 is a negative. Task 23 (line 297) checks each criterion "against the task that made it true", which cannot work for an absence. Add a grep to Task 23: no `Resolution` in the new modules.

### [NOTE] Task 19 should reuse the existing `--since` parser in `stats.py`

`stats.py` already defines `SINCE_FORMAT` and `_fail` (lines 86–94), and `stats slices` uses them (lines 135–139). Task 19 (line 267) should say to reuse them, so date parsing is not written twice.

### [NOTE] Task 21 asks for a `stats outcomes` section, but `docs/COMMANDS.md` has no `## stats` heading

`docs/COMMANDS.md` has `## review`, `## pr`, `## config` and `## metrology`, but no `## stats`. Name the new heading and where it goes.

### [NOTE] `show` and `set` make the path relative to the cwd without saying what happens outside it

`Path.relative_to` raises `ValueError` for a path outside the cwd, which would print a traceback. Say the command exits 1 with the reason, as it does for the other refusals.

### [NOTE] Task 9 is plumbing with no test of its own and could fold into Task 10

Task 9's only check is "pyright clean; existing executor tests pass". It shares a commit with Tasks 10 and 11 (line 180). Folding it in would remove a task without losing a check. Optional.

### [PASS] The named dispatch prompt tests are the only existing pins that the labelled prompt breaks

I checked the other pins. `test_dispatch_revise_embed.py:117-151` checks order and `endswith`, which still hold. `test_dispatch_ruling.py:66-67` calls `_findings_block` directly, and `:111` checks only the header. `test_dispatch_prompt_identity.py` compares a hash with itself. `test_fallback_path_appends_revise_guidance` has no feedback key. Task 12's list is complete.

### [PASS] Existing pins on review-action output and the `_diff_touches` rename are safe

The exact `outputs`, `findings` and `metadata` pins hold because a test context has no outcome store, so `open_outcomes` does nothing. `_diff_touches` has one caller (`src/squadron/review/addressed/verification.py:91`), and no test imports it.

### [PASS] The new record type is invisible to existing readers, and the real-work report is covered

Every reader that scans all records checks `record_type` or a payload field (`store.py:339, 357, 396, 437, 689`; `grade_store.py:188`; `benchmark_store.py:83`). `MetrologyRecord` ignores unknown fields, so an older build skips the new payload. `sq benchmark recall report --real-work` reads through `list_recipe_reviews` (`src/squadron/cli/commands/benchmark_recall_report.py:46`), which filters on type (`recall_store.py:174`), so Task 6's store-level test covers the design's real-work case.

### [PASS] Constructor and hook sites match Tasks 9, 13 and 14

`ActionContext(... recipe_sink=sink_of(services))` appears at lines 1232, 1975 and 2292, as Task 9 says. `RunServices(` has one pipeline constructor, at line 678. The CLI contexts (`branch_run.py:35`, `commit_run.py:103`, `fix_prompt_run.py:51`) need no change. The planning loop's resolve dispatch runs through `_execute_step` (line 1904), so the executor hook reaches it. The `fix` step's `review:` expands to a review action, so `open_outcomes` covers it.

### Run Digest

- Response length: 32363 chars
- Response is newline-free: no
- Tool calls made: 102
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 103
- Tokens — prompt / cached / cache write / completion / reasoning: 10401787 / 10106026 / 295649 / 167416 / not computed
- Duration: 747.7 s
- Cost: $1.07 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 23
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 23
- Finding-shaped matches — surviving validation: 23

## Resolution

- Task 10 record id and missing reviewers: changed. The id hashes `review_input_files(result)`; a recipe finding without `FINDING_REVIEWERS` raises `TypeError` (a writer bug). The task gate's FAIL return no longer opens a record (mechanical findings, no reviewer), so gate findings never reach that check. Tests added to Task 11.
- Record id whose record `load` cannot find: changed. `start_answer` and `record_answers` log one WARNING and write nothing; tested in Tasks 13 and 16.
- Missing WARNING for a failed diff: changed. Task 15 logs one WARNING when `fix_base.sha` is `None` or the diff has a `failed_command`.
- Rerun with no answerable findings leaves the earlier record: changed. `open_outcomes` deletes the record under the review's id when the review has no answerable finding; `OutcomeStore` gains `delete` (`delete_record`). Tests in Tasks 6 and 11.
- Lowercase severities: changed. Task 1 reads severity as `Severity(str(value).upper())`, as `pipeline/parent_conflict.py` does.
- Dash variants: changed. The separator after the number is optional whitespace then `:`, `-`, `–` or `—`; Task 2 tests an em dash, an en dash and `Finding 2 : fixed`.
- Task 13 too large: changed. Split into Task 12 (`start_answer` and its dispatch hook) with Task 13 (its tests) and its own commit, then Task 15 (`record_answers` and the executor hook) with Task 16. The labelled prompt (now Task 14) still commits with recording, so no commit asks for answers it ignores.
- Task 7 second traversal: changed. `_kept` returns `(finding, reviewers)` pairs and `merged_findings` returns both, from one traversal.
- Walkthrough step 5 cost and slice: changed. `sq run P4 954 --max-cost 10`; 954 is kept as the plan's next slice with no design, since a design pass's spend does not depend on the slice's effort and the cap bounds it.
- Walkthrough counts and reruns: changed. Task 17 uses project id `scratch-955-fixture`; Task 24 runs walkthrough steps 1–4 in a fresh scratch repository with project id `scratch-955`, so its counts see only its own records.
- Task 5 "on first use" (note): changed. Corrected to "opens the store on each call, as `MetrologyStoreRecipeSink` does".
- Whole-word rule and `fixed-up` (note): no change. The design's boundary is kept; a note adds no material.
- `existing: keep` spurious WARNING (note): no change. No shipped pipeline combines `feedback` with `existing: keep`.
- Failed dispatch keeps `fix_base` (note): no change. The next successful answer clears it, as the finding says.
- Negative criterion on `## Resolution` (note): no change. Nothing in the plan reads a review file's sections.
- Reuse the `--since` parser (note): no change; a note adds no material.
- No `## stats` heading in `docs/COMMANDS.md` (note): no change. Task 23 asks for a new section; it does not claim one exists.
- Path outside the cwd for `show`/`set` (note): no change; a note adds no material.
- Fold Task 9 into Task 10 (note): no change; optional.
- PASS (dispatch prompt pins): no change.
- PASS (review-action pins and rename): no change.
- PASS (new record type invisible to readers): no change.
- PASS (constructor and hook sites): no change.
