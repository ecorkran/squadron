---
docType: review
layer: project
reviewType: slice
slice: merge-only-code-that-was-reviewed-and-checked
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261228
dateUpdated: 20261228
reviewedSha: cc706deb9fd6095cdbec747ae97b75fdc8c06ca0
reviewedBlob: a85a6170d7d1dc8aee93570346f72745200249c9
reviewedBlobCurrent: false
parentBlob: 285f3cba06d8c07ce615ead98158f5748f8bda01
parentBlobCurrent: true
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 109
injected:
  - key: input
    path: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md"
    chars: 38161
    sha256: d1fab2ee03886ec8d2f97cda1ae42c6bedfc65c75b2a3def37c7b3cf267e1bba
    whole: true
  - key: against
    path: "project-documents/user/architecture/180-arch.pipeline-intelligence.md"
    chars: 40726
    sha256: 3ea9a9e95d5282982126997dd14a223c72210e921c819fb1457a575c2e208ab6
    whole: true
filesRead:
  - "src/squadron/review/git_utils.py"
  - "src/squadron/review/rounds/changed_lines.py"
  - "src/squadron/review/rounds/scope.py"
  - "src/squadron/review/saved_review.py"
  - "src/squadron/review/persistence.py"
  - "src/squadron/pipeline/actions/review_rounds.py"
  - "src/squadron/pipeline/actions/review_outputs.py"
  - "src/squadron/pipeline/actions/review_round_finish.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/pipeline/models.py"
  - "src/squadron/review/addressed/models.py"
  - "src/squadron/pipeline/actions/review_open_check.py"
  - "src/squadron/pipeline/loop_accept.py"
  - "src/squadron/pipeline/branch_ops.py"
  - "src/squadron/pipeline/actions/branch.py"
  - "src/squadron/pipeline/steps/branch.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/pipeline/steps/loop.py"
  - "src/squadron/pipeline/steps/dispatch.py"
  - "src/squadron/pipeline/loop_config.py"
  - "src/squadron/pipeline/sources.py"
  - "src/squadron/pipeline/actions/dispatch.py"
  - "src/squadron/core/process_runner.py"
  - ".squadron.toml"
  - "src/squadron/data/pipelines/P6.yaml"
  - "src/squadron/config/manager.py"
  - "src/squadron/config/keys.py"
  - "src/squadron/review/template_inputs.py"
  - "src/squadron/cli/commands/review.py"
  - "src/squadron/data/templates/code.yaml"
  - "src/squadron/pipeline/actions/review_recipe.py"
  - "src/squadron/pipeline/branch_rules.py"
  - "tests/pipeline/test_executor_loop_body.py"
  - "tests/pipeline/test_resume_paused_loop_contract.py"
  - "tests/review/test_persistence.py"
  - "src/squadron/review/addressed/screens.py"
  - "src/squadron/pipeline/guarded_commit.py"
searches:
  - "grep _snapshot_working_tree|resolve_slice_diff_range|_find_merge_commit|def changed_paths|def range_end|DEVLOG_FILE|DOCS_ROOT|def latest_review|def later_round_inputs|class RoundPlan|def finish_later_round|def merge_slice_branch|def _catch_up|def _require_checked_tasks|class SubprocessRunner|def resolve_\u2026 in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/review/**/*.py in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/pipeline/**/*.py in /Users/manta/source/repos/manta/squadron"
  - "grep reviewedSha|review_range_end|reviewedTree|pmAccepted|providerFailure in /Users/manta/source/repos/manta/squadron/src"
  - "grep def read_findings|def concern_plus|def latest_review|def finish_later_round|def _unreviewed_round|stamp_range_end|resolve_round\\(|round_scope_of|require_diff\\(|resolve_slice_diff_range|def _review\\b|async def _review|skipped in /Users/manta/source/repos/manta/squadron/src"
  - "grep def read_findings|def concern_plus|def open_check|def latest_review|async def finish_later_round|def _unreviewed_round|stamp_range_end\\(|stamp_range_end_off_thread\\(|resolve_round\\(|round_scope_of\\(|require_diff\\(|resolve_slice_diff_range\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep class ActionResult|findings|skipped|def success|class ActionType in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/models.py"
  - "grep class BranchFailure|class MergeOutcome|def _merge_message|class MergeResult|def read_integration_target|UNFINISHED_TASKS|GATE|def is_ancestor|def branch_behind_count|def branch_work_count|def current_branch|Closes in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep action\\.success|on_exhaust|awaits_human|def _loop_done|exhausted|def run_loop|until|BranchFailure|FAILURE_OUTPUT|when in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/loop.py"
  - "grep action\\.success|on_exhaust|awaits_human|exhausted|\\bbranch_failure|def _run_loop|loop_accept|record_decision_accept|ExecutionStatus\\.PAUSED in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep action\\.success|class LoopCondition|feedback|ROUND_SCOPE_KEY|round_scope|_ALLOWED_KEYS = |known_keys|class StepTypeName|BRANCH = |_KNOWN_KEYS|\"when\" in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep class DispatchFeedback|ACTION_SUCCESS|action\\.success|class ExhaustBehavior|def evaluate_condition in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep commit|ACCEPT_DECISION|--decision in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/loop_accept.py"
  - "grep --decision|ACCEPT_DECISION|\"accept\" in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def merge|def _describe|def update|--accept|op=|BranchOp|\"update\"|\"merge\"|\"enter\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/branch_run.py"
  - "grep class SubprocessRunner|def run|timeout|killpg|process group|FileNotFoundError|def __init__|class .*Result|async def|dataclass in /Users/manta/source/repos/manta/squadron/src/squadron/core/process_runner.py"
  - "grep merge|accept-threshold|review-model|code-review-model|slice\\.index|on_exhaust|loop:|feedback|params:|^  [a-z-]+:|model:  in /Users/manta/source/repos/manta/squadron/data/pipelines"
  - "list_files **/{P6,P56,P456,implement,implement-plan,example}.yaml in /Users/manta/source/repos/manta/squadron"
  - "list_files **/{test_branch_merge,test_branch_run,test_branch_composition,test_branch,test_branch_when,test_known_keys,test_builtin_pipelines,test_prompt_renderer,test_code_pipelines_branching,test_implement_plan,test_changed_lines}.py in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files {docs/PIPELINES.md,CHANGELOG.md,.squadron.toml,.gitignore,src/squadron/cli/commands/checks_run.py,src/squadron/pipeline/checks.py,src/squadron/review/code_content.py} in /Users/manta/source/repos/manta/squadron"
  - "grep squadron\\.toml|\\.squadron|DEVLOG|\\.env in /Users/manta/source/repos/manta/squadron/.gitignore"
  - "grep merge|accept|review-model|code-review-model|merge-attempts|accept-threshold|slice\\.index|on_exhaust|feedback|slice:|params:|^  [a-z-]+:|^[a-z-]+: in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines/P6.yaml"
  - "grep merge|code-review-model|review-model|accept-threshold|slice\\.index|slice:|on_exhaust|branch:|loop:|round_scope|feedback in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep loop|_branch|merge|def render_(loop|step|branch)|LoopStep|StepTypeName\\.LOOP in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/prompt_renderer.py"
  - "grep _branch|merge in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_prompt_renderer.py"
  - "grep def _enter_through_merge|_enter_through_merge|def test_.*merge|StepTypeName\\.LOOP|\"merge\" in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_builtin_pipelines.py"
  - "grep review-(code|\\*)|review\\.code|reviews_dir|REVIEWS_DIR|def review_file|file_name|def review_path|code\\. in /Users/manta/source/repos/manta/squadron/src/squadron/review/persistence.py"
  - "grep Unsupported config type|def load_config|def project_config_path|def user_config_path|def set_config|def config_set|def _validate|KNOWN|unknown key|class ConfigKey|\"checks|tomllib|def read_|def _merge in /Users/manta/source/repos/manta/squadron/src/squadron/config"
  - "grep _snapshot_working_tree|snapshot_working_tree in /Users/manta/source/repos/manta/squadron"
  - "grep diff_exclude_patterns|class ReviewTemplate|\"code\"|BuiltinReviewTemplate\\.CODE in /Users/manta/source/repos/manta/squadron/src/squadron/review/templates"
  - "grep diff_exclude_patterns|\"files\"|\"diff\" in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep diff_exclude_patterns in /Users/manta/source/repos/manta/squadron"
  - "grep def _base_inputs|params\\.get\\(\"diff\"\\)|\"diff\" in|\\\"files\\\"|params\\.get\\(\"files\"\\)|def _resolve_slice_inputs in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep _classify_recipe|def _alias_model|recipe_ref|template\\.diff_exclude|assert_reviewable_scope in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep EXECUTOR_STEP_KEYS|EXECUTOR_OWNED|\"when\"|WHEN_KEY in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep latest_review\\(|assert_command_scope\\(|has_command in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep dry.run in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep op: merge|op: \"merge\"|\"op\": \"merge\"|op = \"merge\"|op: merge in /Users/manta/source/repos/manta/squadron"
  - "grep action\\.success in /Users/manta/source/repos/manta/squadron"
  - "grep must be one of \\[.*(whole|review|changes)|reviewedSha:|assert_command_scope in /Users/manta/source/repos/manta/squadron"
  - "grep merge in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/branch_rules.py"
  - "grep op: merge|\"merge\"|op.*merge|accept in /Users/manta/source/repos/manta/squadron/tests/pipeline"
  - "grep action\\.success in /Users/manta/source/repos/manta/squadron/tests"
  - "grep decision|ACCEPT|accept in /Users/manta/source/repos/manta/squadron/tests/cli/commands/test_run.py"
  - "grep ACCEPT_DECISION|decision in /Users/manta/source/repos/manta/squadron/tests/pipeline"
  - "grep ACCEPT_DECISION|accept_decision|accepted=True|decision.*accept in /Users/manta/source/repos/manta/squadron/tests/pipeline"
  - "grep 'whole', 'changes'|\\['whole'|reviewedSha|dateUpdated: |== \\[.*\\\"---\\\"|frontmatter ==  in /Users/manta/source/repos/manta/squadron/tests"
  - "grep byte|exact|golden|snapshot in /Users/manta/source/repos/manta/squadron/tests/review/test_persistence.py"
  - "grep ^(reviewType|targetKind|sourceDocument|reviewedSha|project|docType): in /Users/manta/source/repos/manta/squadron/tests/review/fixtures"
  - "grep CONFIG_KEYS in /Users/manta/source/repos/manta/squadron/tests"
  - "grep merge_slice_branch\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep . in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep . in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep . in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep BranchAction|_run_op|execute\\(|merge_slice_branch|enter_slice_branch|import in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/branch_run.py"
  - "grep def compute_diff_since|def _diff_since|diff_since in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep DOCS_ROOT|planning|on the target|refuse|not on|slice branch|parse_slice_branch|def guard in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/guarded_commit.py"
  - "grep def commit_paths|def plan_commit|slice branch|DOCS_ROOT|is_planning|planning in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/commit_plan.py"
  - "list_files project-documents/user/architecture/180-arch.pipeline-intelligence.md in /Users/manta/source/repos/manta/squadron"
sectionsInDocument: 37
sectionsCovered: 37
effort: xhigh
turns: 110
promptTokens: 8919898
cachedTokens: 8627068
cacheWriteTokens: 292738
completionTokens: 166005
durationSeconds: 680.6
costUsd: 1.0106
costBasis: provider
runId: run-20261229-p456-c3b3eb54
squadronVersion: 0.26.10
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "The \"already merged\" path relies on a return that does not fire in the loop"
    location: "src/squadron/pipeline/branch_ops.py:339"
  - id: F002
    severity: concern
    category: correctness
    summary: "`--decision accept` does not commit the review file"
    location: "src/squadron/pipeline/loop_accept.py:30"
  - id: F003
    severity: concern
    category: error-handling
    summary: "A refused commit in `update` or `merge` does not end the loop as a branch failure"
    location: "src/squadron/pipeline/actions/branch.py:91"
  - id: F004
    severity: concern
    category: correctness
    summary: "The unreviewed-files plan leaves `earlier_end` unset, so the open check measures the wrong range"
    location: "src/squadron/pipeline/actions/review_open_check.py:83"
  - id: F005
    severity: concern
    category: integration
    summary: "The \"skipped\" result and the `latest_review` change have no defined mechanism"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:297"
  - id: F006
    severity: concern
    category: correctness
    summary: "`feedback: merge` cannot see the PM's acceptance from run state"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:291"
  - id: F007
    severity: concern
    category: correctness
    summary: "Rule 2 ends the loop on a failed branch action, but unfinished tasks must pause"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:300"
  - id: F008
    severity: concern
    category: alignment
    summary: "`reviewedTree` on the review model is out of 180's scope"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:94"
    conflictsWith: "project-documents/user/architecture/180-arch.pipeline-intelligence.md"
  - id: F009
    severity: concern
    category: proportionality
    summary: "Overweight: several parts can be cut"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:503"
  - id: F010
    severity: concern
    category: scope
    summary: "Special Considerations says this slice's own run merges"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:503"
  - id: F011
    severity: note
    category: alignment
    summary: "Action-success loops change behavior beyond the accept requirement"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:302"
  - id: F012
    severity: note
    category: error-handling
    summary: "Reading the review file can raise an error no caller catches"
    location: "src/squadron/review/saved_review.py:53"
  - id: F013
    severity: note
    category: state
    summary: "A missing review file with an earlier result leaves a state only a person can end"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:185"
  - id: F014
    severity: note
    category: integration
    summary: "The commit helper for the slice branch is unnamed, and the design misstates the 180 exception"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:292"
  - id: F015
    severity: note
    category: integration
    summary: "Grammar and config touch points the design does not list"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:211"
  - id: F016
    severity: note
    category: operator
    summary: "Existing clones with an untracked `.squadron.toml` cannot pull the change as written"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:206"
  - id: F017
    severity: note
    category: operator
    summary: "The walkthrough pathspec `:(top)` is unverified"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:426"
  - id: F018
    severity: note
    category: testing
    summary: "The byte-snapshot test pins slice code review bytes"
    location: "tests/review/test_persistence.py:1173"
  - id: F019
    severity: pass
    category: alignment
    summary: "The grammar additions match 180's list"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:272"
  - id: F020
    severity: pass
    category: integration
    summary: "`SubprocessRunner` provides what D3 and D4 rely on"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:208"
  - id: F021
    severity: pass
    category: alignment
    summary: "Moving `DEVLOG_FILE` keeps the layering"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:160"
---

# Review: slice — slice 204

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] The "already merged" path relies on a return that does not fire in the loop

Slice line 256 says `merge_slice_branch`'s existing "already merged" return "makes the same call" as `update`. That return fires only when the checkout is already on the target (`current == target and _is_ancestor(...)`, branch_ops.py:339-340). A slice branch merged while the checkout is on the slice branch falls through to `_checkout(target)` and `git merge --no-ff` (branch_ops.py:354-355). Git answers "Already up to date", and the code returns `MergeOutcome.MERGED` with no merge commit. The gate signature at slice line 248, `merge_problems(slice, accept, cwd, cf_client)`, also cannot receive the first parent of the merge commit that line 256 says `update` passes as the target side. Fix: add a target-ref parameter to the gate, say the gate runs before the target checkout, and state where `update` leaves the checkout in this case.

### [CONCERN] `--decision accept` does not commit the review file

Slice line 312 says accept "stamps `pmAccepted` ... and commits it. This slice reuses that unchanged." `stamp_pm_acceptance` writes the frontmatter with `update_frontmatter` (loop_accept.py:54) and returns. Nothing commits it, and the executor calls only `record_decision_accept` (executor.py:2138). The file stays dirty until the next `update` commits it (slice line 292). Fix: remove "and commits it", say the next `update` commits the accepted file, and add a resume test where the run is killed between accept and `update`.

### [CONCERN] A refused commit in `update` or `merge` does not end the loop as a branch failure

Slice lines 295 and 341 say a refused review-file commit "fails the branch step and ends the loop". `BranchAction.execute` catches only `MergeFailedError`, `NoDesignFileError` and `SliceNotInPlanError` (branch.py:94-99). `_write_or_unknown` raises `GitEnvironmentError` on a failed commit (branch_ops.py:310-316), which propagates and ends the run. Either map a refused commit to `MergeFailedError(BranchFailure.OTHER)` so rule 2 (slice line 300) applies, or change the row.

### [CONCERN] The unreviewed-files plan leaves `earlier_end` unset, so the open check measures the wrong range

Slice line 177 builds the difference review's `RoundPlan` from the earlier review, `reviewable_files`, `round_range` and `whole_range`, and does not set `earlier_end`. `open_check` runs whenever the earlier review has CONCERN+ findings. `_round_diff` asserts `plan.earlier_end is not None` (line 85), then calls `compute_diff_since(plan.earlier_end, ...)` (line 87). That function diffs the base against the working tree (review/addressed/screens.py:87-102), not against `round_range`. After catch-up the working tree holds target commits, so a target-side change to a file with an earlier finding can read as the slice's own fix. Fix: set `earlier_end` to the reviewed tree, measure over the unreviewed round range, and state why.

### [CONCERN] The "skipped" result and the `latest_review` change have no defined mechanism

Lines 297 and 304 say a skipped action succeeds and `latest_review` ignores a skipped review. Line 180 relies on the same skip. The design names no field that marks a result skipped. Two constants already use the literal `"skipped"`: `SKIPPED_OUTPUT` (branch_ops.py:71) and `SKIPPED_KEY` (actions/dispatch.py:394). Line 504 lists five callers of `latest_review`, but `loop_resolve.py:51-52` and `parent_conflict.py:118` also call it, so the change reaches them too. Fix: name one shared constant for the marker and state the intended effect on those two callers.

### [CONCERN] `feedback: merge` cannot see the PM's acceptance from run state

Line 291 builds the fix prompt from the review's findings "when its verdict is below `accept` and not accepted". The dispatch reads the last review from run state (`latest_review` in `_resolve_feedback_prompt`, dispatch.py:1134), and run state never records the acceptance. Line 313 says only the file records it. As written, an accepted FAIL with failed commands sends the accepted findings to the fix model, which contradicts line 313. Fix: have `feedback: merge` read `pmAccepted` from the review file through the same reader the gate uses.

### [CONCERN] Rule 2 ends the loop on a failed branch action, but unfinished tasks must pause

Rule 2 ends the loop at once on any failed branch action except a gate refusal. `UNFINISHED_TASKS` is `awaits_human` (actions/branch.py:110), which makes the step PAUSED (executor.py:1357-1358), and the loop returns paused at its pause check (executor.py:2237). Line 129 says "else pause, as today", and the test at line 472 says "the run pauses". The rule as written contradicts both. Fix: exempt `awaits_human` results from rule 2 and say so.

### [CONCERN] `reviewedTree` on the review model is out of 180's scope

Line 95 adds `reviewedTree` to the review result in `models.py`, and line 96 adds `pmAccepted` to the reader. 180's Out of Scope list excludes "Changes to the review system's core models" (180 line 732). The file writer already takes `reviewed_sha` as a parameter and writes it (review/persistence.py:569), so the tree can follow the same path without a model change. Fix: pass the tree beside `reviewed_sha` and drop the `ReviewResult` change, or justify the exception in the design.

### [CONCERN] Overweight: several parts can be cut

Cut candidates:
- Special Considerations (lines 503-509): the file-size, exception-handling and DRY points restate project rules.
- Value (lines 47-52) repeats the Overview's bullets (lines 37-45).
- `ChecksStatus.NOT_CONFIGURED` (line 224) duplicates "the command list is empty". Derive "not configured" from the empty list and drop the enum member and its extra places.
- Verification step 7 (lines 437-441) is a check this slice does not perform.
- `checks.timeout_s` (lines 203, 210) can be a constant unless the project needs to tune it. If it stays, it is the only config key this slice adds beyond `checks.commands`.

### [CONCERN] Special Considerations says this slice's own run merges

"The run that implements this slice merges with the installed `sq`, not the new code." This describes a merge of this slice's own branch, which happens after its code review and outside its tasks. Remove the sentence.

### [NOTE] Action-success loops change behavior beyond the accept requirement

Rules 3 and 4 change every loop with `until: action.success`. The shipped `src/squadron/data/pipelines/example.yaml` and `tests/pipeline/test_executor.py` (lines 1059, 1218) use that condition. The design's CHANGELOG line (line 290) covers only the required `accept`. Add a CHANGELOG line for these two changes.

### [NOTE] Reading the review file can raise an error no caller catches

The gate reads the file through `read_saved_review`, which raises `SavedReviewError` on a missing, non-UTF-8 or non-review file (saved_review.py:53-63). Line 250 lists missing, provider-failure and no-`reviewedTree` problems but not this one. The run fails, which is safe, but the gate should name it as a problem so the loop refuses with a reason.

### [NOTE] A missing review file with an earlier result leaves a state only a person can end

The skipped row writes nothing ("skipped, no file written"). If the review file is gone while run state holds the earlier review, which a kill between archive and write can cause (persistence.py:1010-1015), the gate refuses "no code review file" each round. `--decision accept` has no file to stamp, and only a manual `sq review code` clears it. Fix: the skip applies only when the review file exists; otherwise run the whole-slice review.

### [NOTE] The commit helper for the slice branch is unnamed, and the design misstates the 180 exception

`update` and `merge` commit on the slice branch. The existing `commit` step's guard refuses any commit off the integration target (guarded_commit.py:72-75), so the design must name the helper it uses. Line 293 calls this "the one exception" that 180 names. 180 line 64 already excludes code on its own slice branch and names the review file for `update` and `merge`.

### [NOTE] Grammar and config touch points the design does not list

- `steps/branch.py` `expand` forwards only `op`, `slice` and `when` (lines 78-83), so `accept` must be added there.
- `checks.commands` must be registered in `CONFIG_KEYS` (config/keys.py:74). Otherwise `set_config` raises `KeyError` (config/manager.py:187-188), not the "Unsupported config type" line 211 quotes, and `load_config` drops the key with a WARNING (manager.py:102-106).

### [NOTE] Existing clones with an untracked `.squadron.toml` cannot pull the change as written

Removing the `.gitignore` entry makes the file tracked. A clone that already has an untracked `.squadron.toml` gets git's "untracked working tree file would be overwritten" error on pull. The design gives no step for it. State one: move or delete the local copy before pulling.

### [NOTE] The walkthrough pathspec `:(top)` is unverified

The step passes `':(top)'` with no pattern. I could not run git here, so I cannot confirm git accepts it. If it does not, replace it with an explicit top-level pathspec and re-verify.

### [NOTE] The byte-snapshot test pins slice code review bytes

`test_clean_pass_artifact_is_byte_identical_to_the_pre_change_snapshot` formats a slice code review and compares it with `tests/review/fixtures/clean_pass_artifact.md`. The new key holds only if the formatter emits `reviewedTree` solely when a tree is supplied. Line 95 should say so, and the test should be listed if its fixture changes.

### [PASS] The grammar additions match 180's list

The `checks:` step, `branch: { op: update }`, `accept` on `branch: merge`, `round_scope: unreviewed`, `feedback: merge` and `when` on `loop:` match 180 line 53. `when` is absent from the loop's known keys and from `EXECUTOR_STEP_KEYS` (steps/loop.py:30-44; steps/protocol.py:12), so adding it is real work. The five merge pipelines exist and use the parameter names the design gives.

### [PASS] `SubprocessRunner` provides what D3 and D4 rely on

`SubprocessRunner.run` is synchronous, runs each child in its own process group, kills the group and raises `ProcessTimedOutError` on timeout, and raises `ProcessNotFoundError` for a missing program (core/process_runner.py:113-161). It returns no output on timeout, so line 208's "no output to show" holds.

### [PASS] Moving `DEVLOG_FILE` keeps the layering

`DEVLOG_FILE` is defined in `pipeline/commit_plan.py:39` and imported by `pipeline/actions/devlog.py:12`. Moving the constant to `review/code_content.py` and importing it from `commit_plan.py` keeps the dependency pipeline → review, the allowed direction. The re-export keeps devlog's import path.

### Run Digest

- Response length: 28844 chars
- Response is newline-free: no
- Tool calls made: 109
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 110
- Tokens — prompt / cached / cache write / completion / reasoning: 8919898 / 8627068 / 292738 / 166005 / not computed
- Duration: 680.6 s
- Cost: $1.01 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 21
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 21
- Finding-shaped matches — surviving validation: 21

## Resolution

- F001: changed. D5's gate takes the target-side ref as a parameter, and `update` leaves the checkout on the target when the branch is already merged, so the existing return fires. The resume test case covers both checkouts.
- F002: changed. D7 now says the executor commits the stamp only for a loop with `commit_each_iteration` (`executor.py:1827`), and that the merge loop's next `update` commits it. Added the test case for a kill between accept and `update`.
- F003: changed. D6, the failure table and the test case now say a refused commit raises `GitEnvironmentError` and ends the run. It is not mapped to an item failure, because the next batch item could not leave the slice branch with that file uncommitted.
- F004: changed. D2 sets `earlier_end` and `this_end` to the two ends of the round range. `earlier_end` is the synthetic tree, not the reviewed tree as suggested: measuring from the reviewed tree would still include the target's changes.
- F005: changed. D6 names one marker, `SKIPPED_KEY`, moved to `pipeline/models.py`, and says why `loop_resolve.py` and `parent_conflict.py` are not affected.
- F006: changed. D6's `feedback: merge` reads `pmAccepted` from the review file, as the gate does.
- F007: changed. Rule 2 exempts results that wait on a person. The same rule wrongly said a conflict stops the single-slice pipelines as failed; under `on_exhaust: checkpoint` they pause, and it now says so.
- F008: changed. `reviewedTree` is passed to `save_review_result` as a parameter, and `ReviewResult` does not change.
- F009: changed in part. Cut the file-size and check-output points, `ChecksStatus.NOT_CONFIGURED` and walkthrough step 7, and reduced Value to one sentence, which the slice design guide requires. Kept `checks.timeout_s`, because suite length differs by project and a constant could fail every merge of a slow one. Kept the note on the binding rule's copies, which answers an earlier review's finding.
- F010: changed. Removed the sentence.
- F011: deferred to the task breakdown. The CHANGELOG entry should also cover loop rules 3 and 4.
- F012: deferred to the task breakdown. The run already fails safely; the gate task should report `SavedReviewError` as a problem.
- F013: rejected. A missing review file has no usable `reviewedTree`, and D2 then reviews the whole slice instead of skipping.
- F014: changed in part. Corrected the statement about the 180 exception. The helper's name is left to the task breakdown.
- F015: no change. The component list already has `steps/branch.py` and `config/keys.py` as changed, and once the key is registered `sq config set` gives the quoted error.
- F016: deferred to the task breakdown. The CHANGELOG entry should tell existing clones to move their untracked `.squadron.toml` before pulling.
- F017: no change. I ran the pathspec in this repository: git accepts `:(top)` and the exclusions work.
- F018: no change. The key is written only when a tree is supplied, like the other optional keys, so the fixture does not change.
- F019: no change needed (pass).
- F020: no change needed (pass).
- F021: no change needed (pass).
