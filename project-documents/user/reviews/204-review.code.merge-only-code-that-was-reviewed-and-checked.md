---
docType: review
layer: project
reviewType: code
slice: merge-only-code-that-was-reviewed-and-checked
targetKind: slice
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: FAIL
verdictSource: derived
sourceDocument: project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261228
dateUpdated: 20261228
reviewedSha: 6b7cf6769bfef8d85e46752a1097321ade59e8d5
reviewedTree: 6bb94c02d43c46101e98d8993180cc081594692e
reviewedBlob: ad60b68d147acbd35c6d200c422d8f067f63907f
reviewedBlobCurrent: true
parentBlob: 285f3cba06d8c07ce615ead98158f5748f8bda01
parentBlobCurrent: true
injected: []
filesRead:
  - "src/squadron/pipeline/branch_commits.py"
  - "src/squadron/pipeline/merge_gate.py"
  - "src/squadron/pipeline/branch_ops.py"
  - "src/squadron/review/code_content.py"
  - "src/squadron/pipeline/checks.py"
  - "src/squadron/pipeline/commit_plan.py"
  - "src/squadron/pipeline/guarded_commit.py"
  - "src/squadron/pipeline/branch_update.py"
  - "src/squadron/pipeline/git_ops.py"
  - "src/squadron/review/git_utils.py"
  - "src/squadron/core/process_runner.py"
  - "src/squadron/data/templates/code.yaml"
  - "src/squadron/review/review_client.py"
  - "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md"
  - "src/squadron/pipeline/actions/review_rounds.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/pipeline/loop_config.py"
  - "src/squadron/pipeline/loop_accept.py"
  - "src/squadron/pipeline/item_resume.py"
  - "tests/pipeline/test_item_resume_body.py"
  - "src/squadron/pipeline/writer_trailer.py"
  - "src/squadron/pipeline/actions/review_unreviewed.py"
searches:
  - "grep def changed_paths|def subject_paths|def staged_verdict|class SubjectPaths|def contains|def is_archived_review in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def run_git_write|def run_git\\b|def run_git\\(|def verify_git_state|def branch_behind_count|def merge_commit_of|def read_integration_target|def slice_branch_name|class GitStateUnknownError|class GitEnvironmentError|class NoDesignFileError|class SliceNotInPlanError|GIT_COMMAND_TIMEOUT|def _checked_git in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def write_new_file in /Users/manta/source/repos/manta/squadron/src/squadron/core/file_write.py"
  - "list_files project-documents/user/{slices,tasks}/204* in ."
  - "grep diff_exclude_patterns in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep exclude|hidden|never shown|vouch|reviewedTree|reviewed tree|round_scope|timeout|cancel|\\*\\.toml|unreviewed in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md"
  - "grep def _candidates|def _candidate\\b|def _candidate\\( in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/commit_plan.py"
  - "grep awaits_human|round_ending_error|_loop_when_result|_loop_accept_decision_result|record_decision_accept|is_merge_loop|accept_completes_loop|loop_is_on|ACCEPT_DECISION in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def project_config_path|def user_config_path|def _read_toml|PROJECT_CONFIG_FILE = in /Users/manta/source/repos/manta/squadron/src/squadron/config/manager.py"
  - "grep ACCEPT_DECISION|accept in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep def _paused_unfinished|def _resume_start_iteration|def resume_iteration_for|def first_unfinished_step in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep item_rerun\\b|class ItemRerun|prior_reviews|restored|accept in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep accept|ItemRerun in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_item_resume_body.py"
  - "list_files tests/pipeline/*item*resume* in ."
  - "grep RoundScope\\.|round_scope is|round_scope ==|round_scope != in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep UNREVIEWED_tree|_unreviewed_round|round_scope= in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep round_scope in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions"
  - "grep \\.round_scope|apply_scope_to_result|finish_later_round in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def _render_review in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/prompt_renderer.py"
  - "grep checks|sq _checks|_branch|action_type in /Users/manta/source/repos/manta/squadron/commands/sq/run.md"
  - "list_files .squadron.toml in ."
  - "grep . in /Users/manta/source/repos/manta/squadron/.squadron.toml"
  - "grep def snapshot_working_tree in /Users/manta/source/repos/manta/squadron/src/squadron/review/git_utils.py"
  - "grep save_review_result\\(|format_review_markdown\\( in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep sq _branch|_branch merge|branch: \\{ ?op: merge|op: merge in /Users/manta/source/repos/manta/squadron/src/squadron/data"
  - "grep UNKNOWN in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep Verdict\\.UNKNOWN in /Users/manta/source/repos/manta/squadron/src/squadron/review"
  - "grep reviewed_tree = range_end_tree|if not files:|if not diff: in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
turns: 56
promptTokens: 6598970
cachedTokens: 6262054
cacheWriteTokens: 336870
completionTokens: 35825
durationSeconds: 257.5
costUsd: 2.411769
squadronVersion: 0.26.10
findings:
  - id: F001
    severity: fail
    category: correctness
    summary: "A repeat whole-slice review records a tree that includes files the reviewer never saw"
    location: "src/squadron/pipeline/actions/review.py:377-378"
  - id: F002
    severity: concern
    category: correctness
    summary: "An `UNKNOWN` review still vouches for the code, so the merge loop never reviews it again"
    location: "src/squadron/pipeline/actions/review_unreviewed.py:70-71"
  - id: F003
    severity: concern
    category: correctness
    summary: "`branch: update` can discard an operator's uncommitted conflict resolution"
    location: "src/squadron/pipeline/branch_update.py:92-106"
  - id: F004
    severity: note
    category: consistency-rot
    summary: "`require_clean_tree` gives phase 6 advice from the merge loop"
    location: "src/squadron/pipeline/branch_ops.py:268-274"
---

# Review: code — slice 204

**Verdict:** FAIL
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 4 findings | $2.4118 |

## Findings

### [FAIL] A repeat whole-slice review records a tree that includes files the reviewer never saw

The design (D1, D2) says any change to a hidden file type after the first review is shown to a reviewer. Hidden types include `*.toml`, `*.yaml` and `*.json`. That only holds when the difference review can be built.

- `showing_every_file` is applied only when `round_plan.is_later`.
- `plan_unreviewed` falls back to a first round at `review_unreviewed.py:60, 63, 66, 69, 75, 78`. Those reviews keep the template's `diff_exclude_patterns`.
- `reviewed_tree` (`review_rounds.py:249-263`) still records the range's end tree. Its `changes_only` guard is false for `unreviewed`.
- The gate then finds no unreviewed files and merges.

For example, a late edit to `pyproject.toml`, or to `.squadron.toml` that drops a check command, is followed by a provider failure in the difference review. The next round reviews the whole slice with that file hidden, records its tree and merges. A resumed run with no matching earlier review does the same.

The same defect occurs in:
- `cli/commands/review.py:1726-1727`: `sq review code <slice>` hides these files but records the tree. This is the command the gate's error message and `commands/sq/run.md` tell the user to run.
- `review_rounds.py:249-263`: a `changes` round that fell back to a first round (`earlier is None`) records the end tree too.

**Fix:** when a review replaces an earlier one and is not the first review of the slice, either show every file or record no tree. The `unreviewed` fallbacks should use `showing_every_file(template)`, and the CLI needs the same rule.

**Test gap:** `_assert_whole_review` in `test_review_unreviewed.py` only checks that `slice.py` is shown. Add a case where a `*.toml` file changed after the first review.

Reviewer: sonnet-high

### [CONCERN] An `UNKNOWN` review still vouches for the code, so the merge loop never reviews it again

`reviewedTree` is written whatever the verdict is (`review.py:382-386`, `cli/commands/review.py:1727`). The parser returns `UNKNOWN` for a reply with no usable verdict or findings, and for a truncated reply that would otherwise pass.

When such a review is saved:
1. `plan_unreviewed` finds no unreviewed files and skips the review.
2. The gate refuses on the verdict.
3. `merge_prompt` has no findings, so the fix dispatch is skipped.

Every round then does nothing until the attempts run out. A resume repeats this until someone re-runs the review by hand or accepts it.

**Fix:** treat a saved `UNKNOWN` verdict like a missing tree (review the whole slice), or do not record a tree for it. The first finding's rule about hidden files applies to that re-review too. Add a test for it.

Reviewer: sonnet-high

### [CONCERN] `branch: update` can discard an operator's uncommitted conflict resolution

A catch-up conflict pauses the run and tells the operator to "resolve on the branch and retry" (`branch_ops.py:308`). Suppose they run `git merge main`, resolve and `git add` the files, then resume before committing. `MERGE_HEAD` then equals the target's tip, so `_abort_interrupted_merge` treats it as a killed run and runs `git merge --abort`. The resolution is lost, and only a WARNING is logged.

The design asks for the abort after a kill, but the code cannot tell a kill from a person's work in progress.

**Fix:** abort only when the index and worktree still match git's automatic merge result. Otherwise raise `GitEnvironmentError` asking the operator to commit or abort. At minimum, the conflict message should say to commit the merge before resuming.

Reviewer: sonnet-high

### [NOTE] `require_clean_tree` gives phase 6 advice from the merge loop

The function is now public and also called by `update_slice_branch` (`branch_update.py:68, 77`). Its message still says to "rerun phase 6" and that "design and tasks commits from this run are kept", which is misleading for a dirty tree found during a merge. It also has no docstring. Let the caller supply the recovery text.

Reviewer: sonnet-high

### Run Digest

- Response length: 4314 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 56
- Tokens — prompt / cached / cache write / completion / reasoning: 6598970 / 6262054 / 336870 / 35825 / not computed
- Duration: 257.5 s
- Cost: $2.41
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
