---
docType: review
layer: project
reviewType: slice
slice: merge-only-code-that-was-reviewed-and-checked
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261228
dateUpdated: 20261228
reviewedSha: 7c1ca9485345d1f5c2ebba1791d25493d70a81f6
reviewedBlob: 78b1e90f8fd68caad1ff2a58c072ef6cc9411201
reviewedBlobCurrent: false
parentBlob: 285f3cba06d8c07ce615ead98158f5748f8bda01
parentBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 91
injected:
  - key: input
    path: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md"
    chars: 31797
    sha256: f95b409238aba62b98ee0857776c6599bf014114e980b01e37f803c9513b6903
    whole: true
  - key: against
    path: "project-documents/user/architecture/180-arch.pipeline-intelligence.md"
    chars: 40565
    sha256: cef5e26b67660183285bbafdaedf9ededb07d6c5b5c725cbada8c828d47f3107
    whole: true
filesRead:
  - "src/squadron/review/git_utils.py"
  - "src/squadron/review/rounds/scope.py"
  - "src/squadron/review/rounds/changed_lines.py"
  - "src/squadron/data/templates/code.yaml"
  - "src/squadron/pipeline/actions/review_rounds.py"
  - "src/squadron/pipeline/actions/review_round_finish.py"
  - "src/squadron/pipeline/branch_ops.py"
  - "src/squadron/pipeline/actions/branch.py"
  - "src/squadron/pipeline/steps/branch.py"
  - "src/squadron/cli/commands/branch_run.py"
  - "src/squadron/data/pipelines/P6.yaml"
  - "src/squadron/pipeline/steps/loop.py"
  - "src/squadron/pipeline/loop_config.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/pipeline/actions/review_outputs.py"
  - "src/squadron/core/process_runner.py"
  - "src/squadron/config/manager.py"
  - ".gitignore"
  - "scripts/test-parallel"
  - ".squadron.toml"
  - "tests/pipeline/test_builtin_pipelines.py"
  - "project-documents/user/architecture/180-slices.pipeline-intelligence.md"
  - "tests/pipeline/actions/test_review_action_single_file.py"
  - "tests/pipeline/actions/test_review_round_scope.py"
  - "src/squadron/pipeline/schema.py"
  - "src/squadron/data/pipelines/implement-plan.yaml"
  - "tests/pipeline/test_branch_rules.py"
  - "src/squadron/pipeline/loop_accept.py"
  - "src/squadron/review/persistence.py"
searches:
  - "grep def (_snapshot_working_tree|snapshot_working_tree|resolve_slice_diff_range|_find_merge_commit|changed_paths|resolve_round|later_round_inputs|finish_later_round|_catch_up|_require_checked_tasks|merge_slice_branch|round_exclusions)\\b in ."
  - "grep \\b(DEVLOG_FILE|DOCS_ROOT|diff_exclude_patterns|class RoundPlan|class RoundScope|class SubprocessRunner)\\b in ."
  - "grep _snapshot_working_tree|changed_paths|merge_slice_branch|BranchFailure|\\bBranchFailure\\. in ."
  - "grep \\b(DEVLOG_FILE|DOCS_ROOT|class RoundPlan|class RoundScope|class BranchFailure|class SubprocessRunner|diff_exclude_patterns|_snapshot_working_tree)\\b in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep \\b(_snapshot_working_tree|changed_paths|merge_slice_branch|resolve_slice_diff_range|_find_merge_commit|round_exclusions)\\b in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files src/squadron/review/rounds/*.py in /Users/manta/source/repos/manta/squadron"
  - "grep action\\.success|on_exhaust|LoopStepType|class .*Loop|\\\"until\\\"|UNTIL|ON_EXHAUST|\\\"when\\\"|WHEN_PARAM|feedback in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "list_files src/squadron/data/pipelines/**/* in /Users/manta/source/repos/manta/squadron"
  - "grep merge|review-model|code-review-model|accept-threshold|on_exhaust|slice:|round_scope|params:|  [a-z-]+: \" in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep def _validate_verdict_count|def _validate_round_scope_vs_gate|def _validate_commit_each_iteration|def _validate_findings_addressed_gates|def _validate_gate_ordering|_sets_changes_round_scope\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/loop.py"
  - "grep prior_outputs\\s*=|prior_outputs=|def _run_loop|def _loop_round|def _run_loop_round|action.success|ACTION_SUCCESS|BranchFailure|on_exhaust|LOOP_EXHAUSTED|def _exhaust|def _loop_message|skipped|SKIPPED|_SKIP in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep def _loop_accept_decision_result|def _loop_failure_status|def _failed_dispatch_error|def _loop_skip_result|def record_decision_accept|def _loop_exhaust in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep nothing reviewable|reviewedSha|REVIEWED_SHA|PM_ACCEPTED_KEY\\s*=|def stamp_pm_acceptance|def latest_review|def review_file_path|def code_review_path|def save_review|REVIEW_FILE|archived|def archive in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^\\s*(async )?def |^class |round_scope|resolve_round|later_round|SKIPPED|skipped|reviewable|EmptyScopeError in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep def load_config|def set_config|def config_set|--project|project_only|PROJECT_ONLY|list\\[str\\]|class ConfigKey|KeyType|_parse_value|def parse_value|tomllib|json\\.loads|def _coerce|def coerce in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files src/squadron/config/*.py in /Users/manta/source/repos/manta/squadron"
  - "grep def load_config|def set_key|def set_value|project|def config_set|def _parse|tomllib|typed|KeyKind|ValueKind in /Users/manta/source/repos/manta/squadron/src/squadron/config"
  - "grep class ConfigKey|class KeyType|value_type|allowed|user_only|project_allowed|scope|ConfigKeyType|type:|kind:|\\bbool\\b|\\bint\\b.*=|value_kind|str \\| int in /Users/manta/source/repos/manta/squadron/src/squadron/config/keys.py"
  - "list_files {.squadron.toml,.gitignore,scripts/test-parallel,scripts/*} in /Users/manta/source/repos/manta/squadron"
  - "grep \\.squadron\\.toml in /Users/manta/source/repos/manta/squadron/.git/index"
  - "grep DEVLOG\\.md in /Users/manta/source/repos/manta/squadron/.git/index"
  - "grep \\.gitignore in /Users/manta/source/repos/manta/squadron/.git/index"
  - "list_files tests/**/{test_branch_merge,test_branch_run,test_branch_composition,test_branch,test_branch_when,test_known_keys,test_builtin_pipelines,test_code_pipelines_branching,test_implement_plan,test_changed_lines,test_branch_catch_up}.py in /Users/manta/source/repos/manta/squadron"
  - "list_files {docs/PIPELINES.md,CHANGELOG.md,tests/pipeline/fixtures/pipelines/slice.yaml,src/squadron/cli/commands/checks_run.py,src/squadron/pipeline/checks.py,src/squadron/pipeline/merge_gate.py,src/squadron/review/code_content.py,src/squadron/review/rounds/__init__.py} in /Users/manta/source/repos/manta/squadron"
  - "grep def (show|code)\\b|--json|resolve_slice_diff_range|dry.run|_branch|hidden=True in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep CONFIG_KEYS|reviewedSha: |must be one of \\['whole'|round_scope|_flag_kind|BranchFailure\\.|op: merge|BranchOp\\.MERGE|\"merged\"|_branch\", \"merge|\\\"merge\\\" in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def (show|code)\\b|\"show\"|name=\"show\"|@review_app\\.command|command\\(\"show\" in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep CONFIG_KEYS|unknown key|\\\"when\\\"|round_scope|must be one of|PROJECT|project=True|len\\(CONFIG_KEYS in /Users/manta/source/repos/manta/squadron/tests/config/test_keys.py"
  - "grep when|unknown|known_keys|_KNOWN_KEYS in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_loop_validation.py"
  - "grep loop|Loop|branch|BRANCH|merge in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/prompt_renderer.py"
  - "grep reviewedSha in /Users/manta/source/repos/manta/squadron/tests"
  - "grep _snapshot|snapshot_working_tree|write-tree|git_dir|squadron-checks|checks in /Users/manta/source/repos/manta/squadron/src/squadron/review/git_utils.py"
  - "grep 204|merge-only|prompt-only|prompt only in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/180-slices.pipeline-intelligence.md"
  - "grep accept-threshold|merge|pinned|params|review-model|code-review-model|on_exhaust in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_builtin_pipelines.py"
  - "grep review_range_end|metadata ==|== \\{\\\"template\\\"|'whole', 'changes'|\\[\\\"whole\\\", \\\"changes\\\"\\]|must be one of \\[ in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ^(class |def |async def )|^\\s{4}(async )?def  in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep def _parse_step|must be a mapping|is None:|not isinstance\\(.*dict\\)|step.*config.*None|null in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/loader.py"
  - "grep dry.run|dry_run in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep StepConfig\\(|def _step_from|def _parse_steps|def parse_step|step_type= in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep exactly one|one step type|single key|len\\(raw|len\\(item\\)|len\\(step\\)|isinstance\\(cfg, dict\\)|cfg or \\{\\}|or \\{\\}\\) in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/loader.py"
  - "grep StepConfig\\(|def load_pipeline_file|def _steps_from|def _build_step|step_type, \\w+ = |for step_type, |\\.items\\(\\)\\): in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep def _expand_step_config in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/schema.py"
  - "grep prior_outputs\\[|running_prior\\[|prior_outputs\\.update|_prior_outputs|def _outputs_of|def _collect_prior|def _prior_from|for result in .*action_results.*prior|prior_outputs = \\{|prior_outputs: dict\\[str, ActionResult\\] =  in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep op: merge|\"op\": \"merge\"|'op': 'merge'|op=\"merge\"|BranchOp\\.MERGE|OP_PARAM: .*merge|\\\"op\\\": BranchOp|op: \\\"merge\\\"|_branch.*merge|merge_slice_branch\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep op: merge|\"op\": \"merge\"|BranchOp\\.MERGE|op=\\\"merge\\\"|_branch.*merge|merge_slice_branch\\(|\\\"merge\\\" in /Users/manta/source/repos/manta/squadron/tests/pipeline"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep ^ in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep def update_frontmatter in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files project-documents/**/*.{py,sh,js,ts,rb,go} in /Users/manta/source/repos/manta/squadron"
  - "grep providerFailure|provider_failure|PROVIDER_FAILURE in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep provider_failure|Provider|PROVIDER in /Users/manta/source/repos/manta/squadron/src/squadron/review/persistence.py"
sectionsInDocument: 37
sectionsCovered: 37
effort: xhigh
turns: 92
promptTokens: 10753518
cachedTokens: 10433374
cacheWriteTokens: 320040
completionTokens: 176722
durationSeconds: 741.6
costUsd: 1.157376
costBasis: provider
runId: run-20261229-p456-c3b3eb54
squadronVersion: 0.26.10
findings:
  - id: F001
    severity: fail
    category: correctness
    summary: "`.squadron.toml` is gitignored, so `checks.commands` never reaches a worktree"
    location: ".gitignore:174-175"
  - id: F002
    severity: fail
    category: correctness
    summary: "Template-hidden code files merge without review"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:176"
    conflictsWith: "project-documents/user/architecture/180-slices.pipeline-intelligence.md"
  - id: F003
    severity: concern
    category: architecture
    summary: "`update` commits slice documents to the slice branch, against the architecture's commit rules"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:280"
    conflictsWith: "project-documents/user/architecture/180-arch.pipeline-intelligence.md"
  - id: F004
    severity: concern
    category: correctness
    summary: "`merge` cannot commit the review file, so a fix round ends the run"
    location: "src/squadron/pipeline/branch_ops.py:343-348"
  - id: F005
    severity: concern
    category: correctness
    summary: "The batch flag for failed checks contradicts `_flag_kind`"
    location: "src/squadron/pipeline/executor.py:2687-2705"
  - id: F006
    severity: concern
    category: under-specification
    summary: "The difference plan's `whole_range` and the review dispatch are unspecified"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:170"
  - id: F007
    severity: concern
    category: under-specification
    summary: "The implement-plan loop example omits `slice: \"{slice.index}\"` on the branch steps"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:269-272"
  - id: F008
    severity: concern
    category: test-coverage
    summary: "The shared-body test cannot find `merge` inside the loop, and the test table does not say so"
    location: "tests/pipeline/test_builtin_pipelines.py:213-220"
  - id: F009
    severity: concern
    category: test-coverage
    summary: "An existing prompt-renderer test pins the merge command and is not in the test table"
    location: "tests/pipeline/test_prompt_renderer.py:351"
  - id: F010
    severity: concern
    category: failure-modes
    summary: "The failure table misses new git and config error paths"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:313-326"
  - id: F011
    severity: concern
    category: failure-modes
    summary: "The prompt-only path has no stated handling for failing checks"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:311"
  - id: F012
    severity: concern
    category: proportionality
    summary: "Scope to cut or defer"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:332"
  - id: F013
    severity: note
    category: existing-code
    summary: "D7 says the acceptance stamp \"changes nothing else\"; it also sets `dateUpdated`"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:297"
  - id: F014
    severity: note
    category: existing-code
    summary: "`accept` should reuse `LoopCondition` rather than a second verdict table"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:240"
  - id: F015
    severity: note
    category: existing-code
    summary: "`devlog.py` imports `DEVLOG_FILE` from `commit_plan`"
    location: "src/squadron/pipeline/actions/devlog.py:12"
  - id: F016
    severity: note
    category: failure-modes
    summary: "An accept that cannot be stamped still stands in run state, but the gate reads the file"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:300"
  - id: F017
    severity: note
    category: scope
    summary: "D1 excludes executable research scripts along with documents"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:155"
  - id: F018
    severity: note
    category: test-coverage
    summary: "Missing test-case lines for rare cases"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:422-446"
  - id: F019
    severity: pass
    category: existing-code
    summary: "The named code interfaces exist as described"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:74-80"
  - id: F020
    severity: pass
    category: correctness
    summary: "Earlier loop rounds stay visible to a later step, so a clean P6 run can make one round"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:343"
  - id: F021
    severity: pass
    category: existing-code
    summary: "The five pipelines have the merge positions and params the design names"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:276"
---

# Review: slice — slice 204

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] `.squadron.toml` is gitignored, so `checks.commands` never reaches a worktree

The design says `.squadron.toml` "is committed and therefore the same in every worktree" (design line 185) and that a slice weakening it "changes a code file, so the change is in the diff" (line 203). In this repo, `.gitignore` lists `.squadron.toml` under "Per-developer squadron project config". `.git/index` has no entry for it; a control search found `DEVLOG.md` and `.gitignore`. Linked worktrees are real here (`branch_ops.py:158-176` registers them), and a new worktree or clone does not get ignored files. So in that checkout `checks.commands` is absent, the run reports `not_configured`, and the merge goes through with only a WARNING (line 205). An edit to the file never appears in any diff, so D1 and D2 never see it either. Fix: store `checks.commands` in a tracked file, un-ignoring `.squadron.toml` or choosing another committed path, and list that `.gitignore` change in Component Structure.

### [FAIL] Template-hidden code files merge without review

Overview line 39 promises that every code file the branch brings to the target is as the last review read it. D1 (line 155) defines a code file as anything outside `project-documents/` and `DEVLOG.md`. Row 2 of the D2 table (line 176) instead skips the review when only `*.md`, `*.yaml`, `*.toml` or lock files changed. Those patterns come from the reviewer's exclusion list (`src/squadron/data/templates/code.yaml:110-123`, which also covers `*.yml`, `*.json` and `*.lock`). That list includes the pipeline definitions the run executes (`src/squadron/data/pipelines/*.yaml`) and `.squadron.toml` itself. Line 203 says a weakened `.squadron.toml` "is in the diff", but row 2 would merge that change unreviewed. Plan entry 204 item (c) excludes only `project-documents/` and `DEVLOG.md`, and says the difference is reviewed. Fix: the merge's unreviewed set uses the D1 code-file set. The reviewer's exclusion list applies only to what the reviewer is shown, which D1 already states for `round_exclusions()`.

### [CONCERN] `update` commits slice documents to the slice branch, against the architecture's commit rules

Architecture line 59 says planning commits land on the target. Line 64 says commits stage only what the step produced, except code on its own slice branch. Line 280 has `update` commit "this slice's own documents (names starting with `{index}-` under `project-documents/user/`)". Those are planning documents that `update` did not produce. Fix: `update` commits code only. Each loop step that writes a document commits it, for example with a `commit` step in the loop. Anything else dirty still stops the run, as the design says.

### [CONCERN] `merge` cannot commit the review file, so a fix round ends the run

The data flow says `merge` commits the review file (design line 130; line 280). But `merge_slice_branch` refuses any dirty tree before it does anything else (`branch_ops.py:343-348`). `BranchAction.execute` catches only `MergeFailedError`, `NoDesignFileError` and `SliceNotInPlanError` (`pipeline/actions/branch.py:91-99`), so the `GitEnvironmentError` escapes and ends the run. Any round whose difference review writes a file hits this, including the "first round fails its checks, second passes" case (Test Cases, line 438) and functional requirement 2 (line 344). The design's `merge_slice_branch` changes (line 100) do not mention this check. Fix: have the loop commit the review file after the review, as `revise-code` does with `commit_each_iteration`. That keeps `merge` a pure merge and matches architecture line 64. Otherwise, name the new order: commit, then gate, then the dirty check.

### [CONCERN] The batch flag for failed checks contradicts `_flag_kind`

Design line 287 says failed checks are flagged `step_failed`. `_flag_kind` returns `REVIEW_UNRESOLVED` for any exhausted loop before it looks at what failed (line 2701). Only a failed `branch` action is special-cased, so an exhausted merge loop whose last failure was checks is flagged `review_unresolved`. Either the design names the change to `_flag_kind` or line 287 changes.

### [CONCERN] The difference plan's `whole_range` and the review dispatch are unspecified

Line 170 says the difference review builds its own `RoundPlan`, but not its `whole_range`, which is a required field (`pipeline/actions/review_rounds.py:119-131`). Two existing consumers read it. `finish_later_round` gates on `plan.whole_range` (`review_round_finish.py:135`), and `_stamp_range_end` stamps `review_range_end` from `round_plan.whole_range` (`actions/review.py:880-885`), so it must end at B. Also, `_review` resolves a round only for `RoundScope.CHANGES` (`actions/review.py:354-358`). The `UNREVIEWED` path needs its own branch that bypasses `resolve_round` and `require_diff`. The design should state both.

### [CONCERN] The implement-plan loop example omits `slice: "{slice.index}"` on the branch steps

In `implement-plan` the item is `as: slice` (`implement-plan.yaml:18`), and every branch and review step there passes `slice: "{slice.index}"` (lines 25, 29, 52, 54). The default `{slice}` (`steps/branch.py:14`) would resolve to the item, not its index. The D6 example has no `slice:` on `branch: update` or `branch: merge`. Line 276 mentions `slice:` only for the review. The design should say the batch loop passes `slice: "{slice.index}"` on every slice-taking step.

### [CONCERN] The shared-body test cannot find `merge` inside the loop, and the test table does not say so

`_enter_through_merge` finds the merge by scanning top-level steps (line 219). `_batch_body()` does the same for `implement-plan`. Once `branch: merge` moves into a loop, `next(...)` raises `StopIteration` in all five parametrized cases (lines 245-251). Design line 337 says this test "covers the merge loop", but it will not without a helper change. The test table row at design line 364 does not mention the helper.

### [CONCERN] An existing prompt-renderer test pins the merge command and is not in the test table

The test asserts `sq _branch merge --slice 105` (line 351) and `["sq _branch merge --slice 152"]` (line 374). Once `sq _branch merge` requires `--accept` (D5, D9), both change. The file is absent from the table at design lines 358-366.

### [CONCERN] The failure table misses new git and config error paths

`_snapshot_working_tree` raises `DiffRangeUnresolvedError` (`review/git_utils.py:763-787`). The checks action would take that snapshot before and after each run, and nothing in the design says how a failure is handled. `BranchAction` does not catch it (see the merge finding above). Invalid `checks.commands` raises `ValueError` (line 202) with no row in the table. Test case line 435 expects "an error naming the key" but not whether it fails the item or ends the run. The synthetic tree build (D2, line 170) has no row either. Each needs a handling strategy and a signal.

### [CONCERN] The prompt-only path has no stated handling for failing checks

D9 renders `update`, `sq _checks` and `sq _branch merge --accept` once and leaves out the fix dispatch. It does not say what the rendered run does when `sq _checks` fails: the exit code, whether the run stops, or what the executing agent is told to do. Failing checks happen in normal use, so this path needs an explicit line.

### [CONCERN] Scope to cut or defer

- **Line 332, `reviewedTree` in `sq review show --json`:** no consumer is named in this design or in plan entry 204. The walkthrough reads the file directly. Cut it.
- **Lines 201 and 436, `sq config set` for list values and the `--project`-only refusal:** the walkthrough edits `.squadron.toml` by hand. Keep the typed reader and let `set` fail with the existing "Unsupported config type" error (`config/manager.py:85`).
- **Line 289, the history note about 180-arch naming this slice:** this restates another document.
- **Lines 322 and 325, "as today" rows:** these describe existing behavior. Keep only the rows that differ.

Keep D9. Without prompt-only rendering, prompt-only runs would lose the merge entirely.

### [NOTE] D7 says the acceptance stamp "changes nothing else"; it also sets `dateUpdated`

`stamp_pm_acceptance` calls `update_frontmatter(..., today=stamp)` (`pipeline/loop_accept.py:54`). That function also stamps `dateUpdated` (`documents/frontmatter.py:146-152`). It also skips files whose verdict is PASS (`loop_accept.py:51-52`). Reword the claim.

### [NOTE] `accept` should reuse `LoopCondition` rather than a second verdict table

`LoopCondition.met_by_verdict` (`pipeline/loop_config.py:31-41`) is documented as the single definition of the verdict sets. It raises for `action.success`. Say the gate uses it, and that `accept` must be a verdict threshold (line 278 should say so).

### [NOTE] `devlog.py` imports `DEVLOG_FILE` from `commit_plan`

The name keeps resolving after the move, because `commit_plan` still imports it. The design should say whether devlog moves to `code_content.py`. Interfaces Required also omits the `DOCS_ROOT` import from `integrations/context_forge.py` that `code_content.py` will need.

### [NOTE] An accept that cannot be stamped still stands in run state, but the gate reads the file

`stamp_pm_acceptance` logs a WARNING and skips an unreadable file, and its docstring says the accept "still stands in run state" (`loop_accept.py:30-36`). The gate reads the file, so the merge refuses. The design should say the run then pauses rather than merges. This is an edge case.

### [NOTE] D1 excludes executable research scripts along with documents

`project-documents/` holds `.py` and `.sh` files, for example under `user/reference/review-recall-results/`. Plan entry 204 sets the exclusion, so the choice is correct. D1 should say these scripts are not product code the gate protects.

### [NOTE] Missing test-case lines for rare cases

Not listed: a check command that times out (D3), one that cannot start (D4), `accept` missing on a merge (line 278), and a failed `pmAccepted` stamp. Each is unlikely in normal use. A line each would cover them.

### [PASS] The named code interfaces exist as described

`_snapshot_working_tree` (one caller), `resolve_slice_diff_range`, `_find_merge_commit`, `RoundPlan`, `later_round_inputs`, `finish_later_round`, `_catch_up`, `_require_checked_tasks`, `merge_slice_branch`, `DEVLOG_FILE`, `round_exclusions`, `RoundScope`, `BranchFailure`, `pmAccepted`, `providerFailure` and `reviewedSha` all exist. `SubprocessRunner` is a bounded, process-group-killing runner that raises distinct errors for a missing program and a timeout, and returns no output on timeout (`core/process_runner.py:102-167`), which matches D3.

### [PASS] Earlier loop rounds stay visible to a later step, so a clean P6 run can make one round

`prior_outputs` carries every earlier round's results into later steps (`executor.py:815-824`), so the merge loop's first round sees the revise loop's review. A 954 later round with no earlier review falls back to a whole review with a WARNING (`review_rounds.py:154-162`), as line 336 says.

### [PASS] The five pipelines have the merge positions and params the design names

The merge is the last step before the summary in P6, and before `devlog` or summary elsewhere. `review-model` is used in P6, `implement` and `implement-plan`; `code-review-model` in P56 and P456. `implement-plan`'s revise loop uses `on_exhaust: fail`. The `accept-threshold` and `merge` params exist in all five.

### Run Digest

- Response length: 29353 chars
- Response is newline-free: no
- Tool calls made: 91
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 92
- Tokens — prompt / cached / cache write / completion / reasoning: 10753518 / 10433374 / 320040 / 176722 / not computed
- Duration: 741.6 s
- Cost: $1.16 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 21
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 21
- Finding-shaped matches — surviving validation: 21
