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
reviewedSha: 28a2a5dec7580a070fcdb104cd5fc8eb568b1e65
reviewedBlob: 51437d26c74a6eecb950ccae91b87002743e67a7
reviewedBlobCurrent: false
parentBlob: 285f3cba06d8c07ce615ead98158f5748f8bda01
parentBlobCurrent: true
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 127
injected:
  - key: input
    path: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md"
    chars: 33770
    sha256: b3ac4e97295ae4ecfccf67821c3b2b7e23b0e09064e805d333b466e91cf8ad72
    whole: true
  - key: against
    path: "project-documents/user/architecture/180-arch.pipeline-intelligence.md"
    chars: 40565
    sha256: cef5e26b67660183285bbafdaedf9ededb07d6c5b5c725cbada8c828d47f3107
    whole: true
filesRead:
  - "src/squadron/review/git_utils.py"
  - "src/squadron/pipeline/loop_accept.py"
  - "src/squadron/pipeline/actions/review_rounds.py"
  - "src/squadron/review/rounds/changed_lines.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/data/templates/code.yaml"
  - "src/squadron/pipeline/actions/review_round_finish.py"
  - "src/squadron/pipeline/actions/review_outputs.py"
  - "src/squadron/cli/commands/review.py"
  - "project-documents/user/architecture/180-slices.pipeline-intelligence.md"
  - "src/squadron/pipeline/branch_ops.py"
  - "src/squadron/pipeline/actions/branch.py"
  - "src/squadron/pipeline/branch_rules.py"
  - "src/squadron/pipeline/steps/branch.py"
  - "src/squadron/pipeline/loop_config.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/pipeline/steps/loop.py"
  - "src/squadron/config/manager.py"
  - "src/squadron/core/process_runner.py"
  - ".squadron.toml"
  - ".githooks/pre-commit"
  - "scripts/test-parallel"
  - "tests/pipeline/test_step_registry.py"
  - "src/squadron/pipeline/prompt_renderer.py"
  - "src/squadron/pipeline/actions/dispatch.py"
  - "src/squadron/pipeline/actions/review_outcomes.py"
  - "src/squadron/pipeline/steps/dispatch.py"
  - "src/squadron/data/pipelines/P6.yaml"
  - "src/squadron/review/rounds/scope.py"
  - "tests/pipeline/test_builtin_pipelines.py"
  - "src/squadron/pipeline/steps/utils.py"
  - "src/squadron/review/template_inputs.py"
  - "tests/pipeline/test_producer_only_executor.py"
  - "src/squadron/pipeline/producer_only.py"
searches:
  - "list_files project-documents/user/architecture/180-* in ."
  - "grep _snapshot_working_tree|snapshot_working_tree|def resolve_slice_diff_range|def _find_merge_commit|def changed_paths|DEVLOG_FILE|DOCS_ROOT in /Users/manta/source/repos/manta/squadron"
  - "grep squadron\\.toml in /Users/manta/source/repos/manta/squadron/.gitignore"
  - "list_files **/{branch_ops,review_rounds,review_round_finish,git_utils,process_runner,scope,code_content,commit_plan,executor,checks,merge_gate}.py in ."
  - "grep _snapshot_working_tree|snapshot_working_tree|def resolve_slice_diff_range|def _find_merge_commit|def changed_paths|DEVLOG_FILE|^DOCS_ROOT|DOCS_ROOT = in /Users/manta/source/repos/manta/squadron/src"
  - "grep _snapshot_working_tree|snapshot_working_tree in /Users/manta/source/repos/manta/squadron/tests"
  - "grep DOCS_ROOT|DEVLOG in /Users/manta/source/repos/manta/squadron/src"
  - "grep ^(THREE_DOT|TWO_DOT|DEFAULT_DIFF_BASE)\\s*=|^def run_git|^from|^import in /Users/manta/source/repos/manta/squadron/src/squadron/review/git_utils.py"
  - "grep reviewedSha|pmAccepted|reviewedTree|class RoundScope|round_scope|class RoundPlan|def later_round_inputs|def finish_later_round|def latest_review in /Users/manta/source/repos/manta/squadron/src"
  - "list_files src/squadron/review/{models,persistence,saved_review}.py in ."
  - "list_files src/squadron/{pipeline/actions/{review,review_rounds,review_outputs,dispatch,checks,branch},pipeline/steps/{checks,branch,loop},pipeline/{executor,prompt_renderer,branch_ops,commit_plan},cli/commands/{review,branch_run,checks_run},config/{keys,manager}}.py in ."
  - "grep stamp_range_end|def range_end|range_end\\(|RANGE_END_KEY|def round_exclusions|def stamp_pm_acceptance|record_decision_accept|stamp_pm_acceptance in /Users/manta/source/repos/manta/squadron/src"
  - "grep diff_exclude_patterns in /Users/manta/source/repos/manta/squadron/src"
  - "grep def no_reviewer_result|def _save_part|def _base_inputs|def _folded|def _part_result in /Users/manta/source/repos/manta/squadron/src"
  - "grep resolve_slice_diff_range|snapshot|reviewedSha|reviewed_sha in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep 204|merge-only|checks in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/180-slices.pipeline-intelligence.md"
  - "grep (?i)merge-only|slice 204|\\b204\\b|reviewed and checked|merge gate in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/180-slices.pipeline-intelligence.md"
  - "grep merge_slice_branch|class BranchFailure|def _catch_up|def _require_checked_tasks|def enter_slice_branch|def branch_enter|already merged|GitStateUnknownError|MERGE_HEAD in /Users/manta/source/repos/manta/squadron/src"
  - "grep merge_slice_branch|BranchFailure|_catch_up|_require_checked_tasks in /Users/manta/source/repos/manta/squadron/tests"
  - "grep Closes|def _merge_message|BranchOp|op:|\"enter\"|\"merge\"|\"update\"|VALID_OPS|valid_ops in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep WHEN_PARAM|\"when\"|action\\.success|ACTION_SUCCESS|UNTIL|until|_flag_kind|exhausted|def _decision|accept in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/loop.py"
  - "grep action\\.success|def _flag_kind|exhausted|decision.*accept|\"accept\"|BranchFailure|UNFINISHED_TASKS|step_failed|branch_conflict|review_unresolved in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep ACTION_SUCCESS|action\\.success|def evaluate_condition in /Users/manta/source/repos/manta/squadron/src"
  - "grep until:|on_exhaust:|accept_if:|skip_if_met|feedback:|merge|pass-threshold|accept-threshold|revise-attempts|max-revisions|merge-attempts in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines"
  - "grep class SubprocessRunner|def run\\(|timeout|process group|killpg|FileNotFoundError|class .*Error|class .*Result in /Users/manta/source/repos/manta/squadron/src/squadron/core/process_runner.py"
  - "grep from squadron\\.integrations|import squadron\\.integrations in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep Unsupported config type|def load_config|metrology\\.|checks\\.|class .*Reader|def get_|typed in /Users/manta/source/repos/manta/squadron/src/squadron/config"
  - "list_files {.squadron.toml,.gitignore,.pre-commit-config.yaml,docs/PIPELINES.md,CHANGELOG.md,.githooks/*,.git/hooks/pre-commit} in /Users/manta/source/repos/manta/squadron"
  - "grep squadron-checks|\\.squadron|pre-commit|core\\.hooksPath in /Users/manta/source/repos/manta/squadron/.gitignore"
  - "list_files scripts/test-parallel* in /Users/manta/source/repos/manta/squadron"
  - "grep ruff|pyright|pytest|\\[tool\\.(ruff|pyright|pytest)|dependency-groups|\\[project\\.optional|\\[tool\\.uv\\] in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep pycache|pytest_cache|ruff_cache|coverage|htmlcov|\\.xml|junit|pyright|\\.venv|squadron-checks|test-results|\\*\\.log in /Users/manta/source/repos/manta/squadron/.gitignore"
  - "grep latest_review|ACCEPT_DECISION|decision.*accept|until: action\\.success|\"action\\.success\"|RoundScope|must be one of|feedback|reviewedSha:|_flag_kind|FlagKind\\.|skip_if_met in /Users/manta/source/repos/manta/squadron/tests"
  - "grep _KNOWN_KEYS|known_keys|unknown key 'when'|\"when\"|BranchStepType|\"op\"|op: merge|op: enter in /Users/manta/source/repos/manta/squadron/tests"
  - "grep merge_slice_branch\\(|BranchOp\\.|op.: .merge.|MERGE in /Users/manta/source/repos/manta/squadron/tests/pipeline"
  - "grep StepTypeName\\.|sorted\\(|== \\[|registered|step_types in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_step_registry.py"
  - "grep action\\.success|accept|decision in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_loop_accept.py"
  - "grep merge_slice_branch|op.: .merge|BranchOp\\.MERGE|\"merge\"|_catch_up|_require_checked_tasks in /Users/manta/source/repos/manta/squadron/tests"
  - "grep \\bcheck(s)?\\b|checks:|checks\\.|\"checks\"|reviewedTree|round_scope in /Users/manta/source/repos/manta/squadron/tests"
  - "grep branch|needs_context_forge|checks|LOOP|BRANCH in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_context_forge_need.py"
  - "grep loop|_branch|merge|def _render|def render in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/prompt_renderer.py"
  - "grep _branch merge|_branch|merge in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_prompt_renderer.py"
  - "grep FEEDBACK|feedback|binding|binding\\b|BINDING|must be one of|\"review\" in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep FEEDBACK_KEY\\b|feedback.*(review|must|one of)|class Feedback|REVIEW_FEEDBACK in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep async def record_answers|def record_answers in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep (?i)(are|is) binding|binding (on|for)|remain binding|binding\\. in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep (?i)(design|design and task|task file)[^.\\n]{0,60}(binding|authoritative|govern|take precedence|override) in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files project-documents/user/reviews/*-review.code.*.md in /Users/manta/source/repos/manta/squadron"
  - "list_files project-documents/user/reviews/{19[0-9],20[0-4]}-review* in /Users/manta/source/repos/manta/squadron"
  - "grep . in /Users/manta/source/repos/manta/squadron/.git/HEAD"
  - "grep def |typer\\.|Option\\(|BranchOp|merge|enter|update|BranchAction|execute in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/branch_run.py"
  - "grep whole', 'changes|\"whole\", \"changes|\\[.whole.,|must be one of \\[ in /Users/manta/source/repos/manta/squadron/tests"
  - "grep feedback|Unknown|DispatchFeedback in /Users/manta/source/repos/manta/squadron/tests/pipeline/steps"
  - "grep feedback in /Users/manta/source/repos/manta/squadron/tests/pipeline/steps/test_dispatch_step.py"
  - "grep _enter_through_merge|def _enter|merge in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_builtin_pipelines.py"
  - "grep must be a (mapping|dict)|not a mapping|step .* must|isinstance\\(.*dict\\)|def _parse_step|def parse_steps|def _step_from in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/loader.py"
  - "grep def unpack_inner_steps|def unpack_steps|def _unpack|step_type_name|for step_name, cfg in|config = |cfg =  in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/utils.py"
  - "grep resolve_slice_diff_range\\(|def _resolve_slice_inputs|\"diff\"\\]\\s*=|inputs\\[\"diff\"\\] in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep providerFailure|class Verdict|PASS = |CONCERNS = |FAIL = |UNKNOWN =  in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep reviewedSha|== \\[|frontmatter.*==|startswith\\(\"---|lines\\[|expected_lines|assert .*\\.splitlines\\(\\) in /Users/manta/source/repos/manta/squadron/tests/review/test_persistence.py"
  - "grep _branch merge|op.: .merge|\"merge\" in /Users/manta/source/repos/manta/squadron/tests"
  - "grep _branch merge|op.: .merge|'op': 'merge'|op=.merge.|BranchOp\\.MERGE in /Users/manta/source/repos/manta/squadron/tests"
  - "grep merge in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_producer_only_executor.py"
  - "grep merge in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_existing_keep.py"
  - "grep def producer_only_definition|NON_PRODUCER_ACTIONS|PRODUCER_STEP|_is_producer|def _keep|def _producer in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep run_lock|RunLock|checkout_lock|acquire in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep if not result\\.success|not result\\.success|result\\.success is False|break$|return .*FAILED|ExecutionStatus\\.FAILED in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep _execute_step_once\\(|for inner_step|for body_step|for inner in|step_result.status is ExecutionStatus|if body_result|body_result\\.status in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep ^\\d+\\. \\[[ x]\\] \\*\\*\\((954|194)\\) in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/180-slices.pipeline-intelligence.md"
  - "grep \\((954|194)\\) in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/180-slices.pipeline-intelligence.md"
  - "grep frontmatter-gate|def frontmatter_gate|unknown (frontmatter )?key|extra=\"forbid\"|additionalProperties|allowed_keys|unexpected key in /Users/manta/source/repos/manta/squadron/src/squadron"
sectionsInDocument: 37
sectionsCovered: 37
effort: xhigh
turns: 128
promptTokens: 14881721
cachedTokens: 14565138
cacheWriteTokens: 316431
completionTokens: 185681
durationSeconds: 783.8
costUsd: 1.350326
costBasis: provider
runId: run-20261229-p456-c3b3eb54
squadronVersion: 0.26.10
findings:
  - id: F001
    severity: fail
    category: correctness
    summary: "A later revise round stamps a reviewed tree over files its diff excluded"
    location: "src/squadron/pipeline/actions/review_rounds.py:202-204"
  - id: F002
    severity: concern
    category: correctness
    summary: "The first whole-slice review certifies files the reviewer was never shown"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:161"
  - id: F003
    severity: concern
    category: proportionality
    summary: "`reviewedTree` duplicates the existing range-end stamp, and the design never names the parser"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:159"
  - id: F004
    severity: concern
    category: under-specification
    summary: "`_review` cannot tell a slice-resolved range from an explicit `diff`"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:160"
  - id: F005
    severity: concern
    category: correctness
    summary: "The \"no unreviewed files\" skip would reach `_unreviewed_round`, which saves a file"
    location: "src/squadron/pipeline/actions/review.py:383-395"
  - id: F006
    severity: concern
    category: under-specification
    summary: "\"The accepted findings are closed\" has no mechanism, and the acceptance is recorded only in the file"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:301"
  - id: F007
    severity: concern
    category: proportionality
    summary: "D7 presents the existing `--decision accept` stamp as new work"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:300"
  - id: F008
    severity: concern
    category: under-specification
    summary: "The typed reader for `checks.commands` cannot tell which file a list came from"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:206"
  - id: F009
    severity: concern
    category: under-specification
    summary: "The gate's locator for the code review file is not specified"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:242"
  - id: F010
    severity: concern
    category: architecture
    summary: "`merge` and `update` commit the review file, which departs from the architecture's commit-scoping rule"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:284"
    conflictsWith: "project-documents/user/architecture/180-arch.pipeline-intelligence.md"
  - id: F011
    severity: concern
    category: error-handling
    summary: "A refused review-file commit has no failure row, and the gate that refuses it is unverified"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md#failure-modes"
  - id: F012
    severity: concern
    category: correctness
    summary: "A `feedback: merge` reply also goes through `record_answers`"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:283"
  - id: F013
    severity: concern
    category: dry
    summary: "The binding rule would exist in six places, not one"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:488"
  - id: F014
    severity: note
    category: under-specification
    summary: "The single-slice outcome of a catch-up conflict is not stated"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:288"
  - id: F015
    severity: note
    category: test-coverage
    summary: "Walkthrough step 5 does not match D1's comparison"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:413"
  - id: F016
    severity: note
    category: test-coverage
    summary: "Walkthrough step 7 cannot be verified in this slice"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:424-428"
  - id: F017
    severity: note
    category: error-handling
    summary: "The snapshot's index copy raises a different error from the one the failure table names"
    location: "src/squadron/review/git_utils.py:773"
  - id: F018
    severity: note
    category: proportionality
    summary: "A dirty tree is refused after the checks and the review have already run"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:446"
  - id: F019
    severity: note
    category: under-specification
    summary: "`DOCS_ROOT` and the `DEVLOG_FILE` importer are not named"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:156"
  - id: F020
    severity: note
    category: correctness
    summary: "Changing `latest_review` reaches more callers than the design lists"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:292"
  - id: F021
    severity: note
    category: under-specification
    summary: "Two smaller interface gaps"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:111"
  - id: F022
    severity: note
    category: correctness
    summary: "An empty slice branch can read as already merged"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md:248"
  - id: F023
    severity: pass
    category: alignment
    summary: "Grammar matches the architecture"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md#technical-decisions"
  - id: F024
    severity: pass
    category: alignment
    summary: "Scope and dependencies match the 204 plan entry"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md#technical-scope"
  - id: F025
    severity: pass
    category: architecture
    summary: "Dependency directions hold"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md#component-structure"
  - id: F026
    severity: pass
    category: test-coverage
    summary: "The test table names files that exist, with the edits they need"
    location: "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md#technical-requirements"
  - id: F027
    severity: pass
    category: correctness
    summary: "A failed check does not end the round"
    location: "src/squadron/pipeline/executor.py:2267-2269"
---

# Review: slice — slice 204

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] A later revise round stamps a reviewed tree over files its diff excluded

Design lines 159-160 say a later round writes `reviewedTree` at its range end when the earlier result has one, and call that "the review covered the whole slice." It does not. `resolve_round` builds the round's reviewable files with the template's `diff_exclude_patterns` (review_rounds.py:202-204), and the code template excludes `*.md`, `*.yaml`, `*.toml`, `*.json` and more (src/squadron/data/templates/code.yaml:110-123). A revise round that edits `pyproject.toml` or a YAML config reviews none of it, yet its stamp names a tree that contains it. The merge loop's unreviewed set is then empty, and the merge commit's `Reviewed:` line covers code nobody read. Design line 156 is also wrong: it says `diff_exclude_patterns` only decides "what the reviewer is not shown", but the same list decides what a round measures. Fix: a later round stamps its range end only when no excluded path differs between the earlier reviewed tree and this one. Otherwise it keeps the earlier tree, so D2 sees the difference. Add a Test Cases line: a revise round edits `pyproject.toml`, and the merge loop reviews it before merging.

### [CONCERN] The first whole-slice review certifies files the reviewer was never shown

Line 161 accepts that the first review's tree covers the types its template leaves out. The reviewer never sees them (code.yaml:110-123; the same list narrows the first-review instructions in review/builders/code.py:127). A `pyproject.toml` added by the implement step would merge with a `Reviewed:` line and no reader. Overview line 39 ("Every code file ... is as it was when the last code review ran, and that review's verdict is good enough") reads as stronger than that. Either state the trade-off in the Overview, or have the first review record the excluded paths it did not show, so the gate treats them as unreviewed.

### [CONCERN] `reviewedTree` duplicates the existing range-end stamp, and the design never names the parser

`stamp_range_end` already records the range end as `review_range_end` (src/squadron/pipeline/actions/review_rounds.py:89-110). It parses the end with `range_end()` (src/squadron/review/rounds/changed_lines.py:136-140), which handles `a..b` and `a...b`. `resolve_slice_diff_range` returns three shapes: `merge_base..snapshot` (src/squadron/review/git_utils.py:845), `merge_base...branch` (:846) and `merge^1..merge^2` (:871). The design's "right side of the review's range" needs `range_end()`, and the design does not say so. Deriving the tree from the stamped `review_range_end` would be wrong, because that stamp is written after the review (review.py:766, 813, 861), while D1 requires the tree at resolution time. The lighter option is one helper that takes the tree at resolution from `range_end()`, called from both `ReviewAction._review` and `sq review code`, with no parallel stamp path.

### [CONCERN] `_review` cannot tell a slice-resolved range from an explicit `diff`

Line 159 says the tree is taken "in `ReviewAction._review` ... when the range is resolved." The pipeline does not resolve the range there. `_diff_range` calls `resolve_slice_diff_range` inside template-input resolution (src/squadron/review/template_inputs.py:52-54), reached through `_resolve_slice_inputs` (src/squadron/pipeline/actions/review.py:339-341, 1113-1132). `_review` receives only `inputs["diff"]`, the same whether it came from the slice or from a step's explicit `diff`. Line 160 needs a stated test, for example "slice resolved and no `diff` in params". Without it an explicit `diff` on a slice review gets the whole-slice key, which is the case line 160 exists to prevent.

### [CONCERN] The "no unreviewed files" skip would reach `_unreviewed_round`, which saves a file

Design line 179 says the no-unreviewed case is "skipped, no file written." With `round_scope: unreviewed`, the plan is a later round with an empty `reviewable_files`. `_review` then takes the existing 954 path, `_unreviewed_round` (review.py:383-395), which calls `_save_part` (review.py:856) and re-derives the verdict with carried findings. That overwrites the saved review. If the new file carries no `pmAccepted`, an accepted FAIL on unchanged code is re-judged and refused. The skip has to return before any save, and the design should name that bypass. The `_unreviewed_round` path is the one this scope must not reuse.

### [CONCERN] "The accepted findings are closed" has no mechanism, and the acceptance is recorded only in the file

`later_round_inputs` carries concern-or-above findings from `plan.earlier` (src/squadron/pipeline/actions/review_rounds.py:146), and `finish_later_round` composes the carried findings (src/squadron/pipeline/actions/review_round_finish.py:107-149). `plan.earlier` is the run-state `ActionResult`. The acceptance writes `pmAccepted` only to the file (src/squadron/pipeline/loop_accept.py:54), so nothing in run state says the findings were accepted. The difference review would therefore still carry the accepted FAIL findings, and its verdict would not come "from the difference alone." Name the field the carry step reads and the point where accepted findings are dropped. Add a Test Cases line for it.

### [CONCERN] D7 presents the existing `--decision accept` stamp as new work

`--decision accept` already stamps `pmAccepted` and `dateUpdated` on the latest review's non-PASS files (src/squadron/pipeline/loop_accept.py:30-71). It is called from executor.py:1665 and 2138, committed by `_commit_decision_accept` (executor.py:2009-2035), and covered by tests/pipeline/test_loop_accept.py:125. The design should reuse `record_decision_accept` and state only the delta: a loop that waits on `action.success` does not complete on accept. Today `_loop_accept_decision_result` completes every loop (executor.py:1374-1389). As written the design would reimplement the stamp.

### [CONCERN] The typed reader for `checks.commands` cannot tell which file a list came from

`load_config` merges defaults, the user file and the project file into one dict (src/squadron/config/manager.py:88-108). A reader given the merged value cannot say whether a list came from `~/.config` or `.squadron.toml`, so "a list in the user file is an error" has no mechanism. The reader has to read `user_config_path()` and `project_config_path(cwd)` itself. The git-ignored-file rule (line 200; Test Cases line 445) names no git call and has no failure-table row. `get_typed_config` has overloads only for bool, int, float and str (manager.py:118-126), so a list reader needs its own overload or function. The claim that `sq config set` refuses a list with "Unsupported config type" checks out (manager.py:85).

### [CONCERN] The gate's locator for the code review file is not specified

The gate runs in `merge_slice_branch`, outside the review action, and must find the slice's code review file. Files are named `<index>-review.code.<slug>.md` under `project-documents/user/reviews/`. The design does not say how the gate finds the file (a run-state path, or a glob on index and slug), which file wins if more than one matches, or how a provider-failure file is recognized (`providerFailure: true`, src/squadron/review/persistence.py:532; read in saved_review.py:73). Name the locator and the fields it reads.

### [CONCERN] `merge` and `update` commit the review file, which departs from the architecture's commit-scoping rule

Architecture line 64 says "Commits stage only what the step produced, except code on its own slice branch." The review step produced the review file and its archives. `update` commits them and `merge` commits the file. Fixing it means either the review step commits its own file, which changes the review action's commit behaviour, or the architecture admits review files as a branch-step exception. Either changes a contract, so the tag is set.

### [CONCERN] A refused review-file commit has no failure row, and the gate that refuses it is unverified

`.githooks/pre-commit` runs `sq events fire commit` on every staged `*.md` and exits non-zero on failure (.githooks/pre-commit:27-38). The default action is `squadron.frontmatter-gate`, which calls `cf validate frontmatter` (src/squadron/events/builtin/frontmatter_gate.py). The `merge` and `update` steps commit markdown, so a refusal is a real outcome, and the failure table has no row for it. Executor precedent is to fail the loop (executor.py:2020-2035). Add a row and a Test Cases line. Whether CF accepts a new `reviewedTree` key is unverified here: `reviewedSha` already passes this gate, which suggests a new key will too.

### [CONCERN] A `feedback: merge` reply also goes through `record_answers`

`executor.py:1310-1315` calls `record_answers` after every successful dispatch that has a `feedback` key. `record_answers` parses the reply against the latest review's findings and writes an outcome record (src/squadron/pipeline/actions/review_outcomes.py:105-130). A merge-fix reply would be recorded as answers to review findings, and the unanswered-finding warning would fire when the fix answered a failed check instead. Exclude `feedback: merge` in that branch, or state that recording is intended.

### [CONCERN] The binding rule would exist in six places, not one

Line 488 says the merge feedback text "is one constant, not a copy in each pipeline." The revise rule is already inline in five pipelines (for example src/squadron/data/pipelines/P6.yaml:46; the same text is in P56, P456, implement and implement-plan). The design adds a sixth copy in code and leaves the five YAML copies alone. Either move the revise rule into one constant that both the YAML revise steps and `feedback: merge` read, or say the copies stay and why.

### [NOTE] The single-slice outcome of a catch-up conflict is not stated

Rule 2 ends the loop "as a failed dispatch does." For P6 and the other single-slice pipelines, the design does not say whether the run pauses or fails, or what the operator does next. A Test Cases line would settle it.

### [NOTE] Walkthrough step 5 does not match D1's comparison

D1 says the comparison uses `--no-renames` (line 155). The walkthrough's `git diff --name-only` does not, so a rename shows only the new name. Add `--no-renames` so the check matches the rule.

### [NOTE] Walkthrough step 7 cannot be verified in this slice

The design says this happens in a later run. Keep it as a deferred check, not a success criterion of 204.

### [NOTE] The snapshot's index copy raises a different error from the one the failure table names

`_snapshot_working_tree` calls `shutil.copyfile` on the real index before any git command runs. A missing index raises `FileNotFoundError`, not `DiffRangeUnresolvedError`, so the row at design line 330 does not hold for that case.

### [NOTE] A dirty tree is refused after the checks and the review have already run

Stray planning documents are refused at the `merge` step (branch_ops.py:343-348), after the checks and review have spent money. Moving that check into `update`, ahead of the spend, costs nothing and avoids the wasted round.

### [NOTE] `DOCS_ROOT` and the `DEVLOG_FILE` importer are not named

`DOCS_ROOT` lives in `squadron.integrations.context_forge` (src/squadron/integrations/context_forge.py:22), which the design does not name. `DEVLOG_FILE` is also imported by `src/squadron/pipeline/actions/devlog.py:12` from `commit_plan`. The design lists only `commit_plan.py` (line 103). Keep a re-export or update the import.

### [NOTE] Changing `latest_review` reaches more callers than the design lists

`latest_review` (src/squadron/pipeline/actions/review_outputs.py:64) is also called from `loop_accept.py:67`, `review_rounds.py:194`, `review_outcomes.py:110`, `dispatch.py:1134` and `executor.py:2147`. Each sees a skipped review once the skip check is added. The design should list them and confirm each is fine with that.

### [NOTE] Two smaller interface gaps

`cli/commands/branch_run.py:73-74` (`_describe`) matches only ENTER and MERGE, so `update` needs a case. The design does not say whether `--accept` is required on `sq _branch merge`. Also, the frontmatter `interfaces: []` (line 10) conflicts with the two items under "Provides to Other Slices".

### [NOTE] An empty slice branch can read as already merged

`merge_slice_branch`'s already-merged test is `_is_ancestor(branch, target)` (src/squadron/pipeline/branch_ops.py:339-340), which is also true for a branch with no commits of its own once the target has moved past it. The review would normally fail first on that branch (review/git_utils.py:873-877), so this is probably unreachable, but the gate would then report "merged without review" for a branch that was never merged.

### [PASS] Grammar matches the architecture

The `checks:` step, `branch: { op: update }`, `accept` on merge, `round_scope: unreviewed`, `feedback: merge` and `when` on `loop:` all match architecture line 53. The merge loop matches the architecture's "merge through a loop" (line 51). The 954-owned later-round machinery is reused, not duplicated, apart from the points above.

### [PASS] Scope and dependencies match the 204 plan entry

Plan entry 204 (`180-slices.pipeline-intelligence.md:71`) asks for the reviewed-tree record, the check step with records, the merge comparison, the excluded paths, the PM-acceptance rule and the resume behaviour. Each is covered by a decision. Dependencies 196, 197 and 954 match the plan entry. The design adds nothing beyond the grammar the architecture already lists.

### [PASS] Dependency directions hold

Moving `DEVLOG_FILE` into `review/code_content.py` keeps `review/` from importing `pipeline/`. Importing `DOCS_ROOT` from `integrations` has precedent (src/squadron/review/persistence.py:18, review_client.py:25).

### [PASS] The test table names files that exist, with the edits they need

Every listed test file exists. `_enter_through_merge` (tests/pipeline/test_builtin_pipelines.py:213-220) does search only top-level steps, so it does need the change the design lists. `test_prompt_renderer.py:351` and `:374` pin the two merge commands the design names.

### [PASS] A failed check does not end the round

The loop body stops only on a failed dispatch. Any other failed inner step "is transient and the round continues." D6's "a failed check does not end the round" therefore holds, though no rule in D6 states it.

### Run Digest

- Response length: 36854 chars
- Response is newline-free: no
- Tool calls made: 127
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 128
- Tokens — prompt / cached / cache write / completion / reasoning: 14881721 / 14565138 / 316431 / 185681 / not computed
- Duration: 783.8 s
- Cost: $1.35 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 27
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 27
- Finding-shaped matches — surviving validation: 27
