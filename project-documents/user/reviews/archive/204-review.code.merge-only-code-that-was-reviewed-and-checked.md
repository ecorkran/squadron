---
docType: review
layer: project
reviewType: code
slice: merge-only-code-that-was-reviewed-and-checked
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261228
dateUpdated: 20261228
reviewedSha: 2d4f496df8c8a79010a2376fe898a59f26cfe3a0
reviewedBlob: 5afc4505af1bbadd46ebe503af86e9f7d8f4fb91
reviewedBlobCurrent: true
parentBlob: 7e29832e264483ec7ff3714bae45c370542a9433
parentBlobCurrent: true
injected: []
filesRead:
  - "src/squadron/pipeline/merge_gate.py"
  - "src/squadron/pipeline/branch_update.py"
  - "src/squadron/pipeline/branch_commits.py"
  - "src/squadron/pipeline/branch_ops.py"
  - "src/squadron/review/code_content.py"
  - "src/squadron/pipeline/checks.py"
  - "src/squadron/pipeline/loop_rules.py"
  - "src/squadron/pipeline/actions/review_unreviewed.py"
  - "src/squadron/pipeline/actions/review_rounds.py"
  - "src/squadron/review/repeat_review.py"
  - "src/squadron/review/saved_review.py"
  - "src/squadron/pipeline/actions/review.py"
  - "src/squadron/review/review_client.py"
  - "src/squadron/review/builders/code.py"
  - "src/squadron/data/templates/code.yaml"
  - "src/squadron/cli/commands/review.py"
  - ".squadron.toml"
  - "commands/sq/run.md"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/review/command_review/run.py"
  - "src/squadron/core/process_runner.py"
  - "src/squadron/core/file_write.py"
  - "src/squadron/pipeline/commit_plan.py"
  - "project-documents/user/reviews/204-review.code.merge-only-code-that-was-reviewed-and-checked.md"
  - "project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md"
  - "src/squadron/data/pipelines/P6.yaml"
  - "src/squadron/data/pipelines/implement-plan.yaml"
  - "src/squadron/data/pipelines/implement.yaml"
  - "src/squadron/data/pipelines/P56.yaml"
searches:
  - "grep template_name|template\\.name|get_template|_load_template in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep diff_exclude_patterns in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def project_config_path|def user_config_path|def _read_toml|PROJECT_CONFIG_FILE = in /Users/manta/source/repos/manta/squadron/src/squadron/config/manager.py"
  - "grep squadron\\.toml in /Users/manta/source/repos/manta/squadron"
  - "list_files .squadron.toml in /Users/manta/source/repos/manta/squadron"
  - "grep merge_loop_actions|is_merge_loop|_single_revise_loop|skip|def render_pipeline|render_step_instructions in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/prompt_renderer.py"
  - "grep _execute_loop_step|_execute_loop_body|_run_loop_rounds|_loop_when_result|_loop_accept_decision_result|record_decision_accept|parse_loop_config|ACCEPT_DECISION in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep FEEDBACK_KEY|DispatchFeedback|\\[\"feedback\"\\]|get\\(\"feedback\"\\) in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep _branch_run|branch merge|_branch merge|_branch enter|when: \"\\{merge\\}\"|op: merge|op: \\{op: merge\\}|branch: \\{ ?op in /Users/manta/source/repos/manta/squadron"
  - "grep RoundScope\\.|round_scope is|round_scope ==|round_scope != in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep round_scope in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions"
  - "grep round_scope|ROUND_SCOPE_KEY in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps"
  - "grep \\.\\.\\.|TREE|tree\\b|rev-parse|commit_range|resolve_range in /Users/manta/source/repos/manta/squadron/src/squadron/review/command_review"
  - "grep def get_positive_int_config in /Users/manta/source/repos/manta/squadron/src/squadron/config/manager.py"
  - "grep def changed_paths in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/guarded_commit.py"
  - "grep class SubjectPaths|def subject_paths|def contains|def is_archived_review|def staged_verdict in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/commit_plan.py"
  - "list_files project-documents/user/{slices,tasks,reviews}/204* in /Users/manta/source/repos/manta/squadron"
  - "grep def writer_models|def with_writer_trailers in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/writer_trailer.py"
  - "grep def _candidates in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/commit_plan.py"
  - "grep D1|D2|D3|D4|D5|D6|D7|D8|D9|hidden|vouch|DEVLOG|toml|Ctrl|timeout|devlog in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md"
  - "grep def _slice_place in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/review.py"
  - "grep def review_artifact_stems in /Users/manta/source/repos/manta/squadron/src/squadron/review/template_inputs.py"
  - "grep def branch_work_count|def merged_slice_branches|def branch_behind_count in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/git_ops.py"
  - "grep merged|def |branch_work|skip in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/item_resume.py"
  - "grep merged|slices_ready_to_implement in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/sources"
  - "grep commit|def execute in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/devlog.py"
  - "grep DEVLOG|commit in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/devlog.py"
  - "grep def _default_diff_to_first_head in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/review.py"
  - "grep RUN_FIRST_HEAD in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep resolve_slice_diff_range|\"diff\" not in|resolve_template_input_parts in /Users/manta/source/repos/manta/squadron/src/squadron/review/template_inputs.py"
turns: 63
promptTokens: 5534929
cachedTokens: 5190793
cacheWriteTokens: 344098
completionTokens: 40423
durationSeconds: 274.0
costUsd: 2.382151
runId: run-20261229-p456-c3b3eb54
squadronVersion: 0.26.10
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Proof for an already-merged branch is lost when any later check run overwrites the record"
    location: "src/squadron/pipeline/merge_gate.py:95-112"
  - id: F002
    severity: note
    category: security-hygiene
    summary: "A slice can change its own check commands without any reviewer seeing it"
    location: "src/squadron/review/repeat_review.py:27-28"
  - id: F003
    severity: note
    category: correctness
    summary: "The already-merged check in `update` accepts an `UNKNOWN` review as proof"
    location: "src/squadron/pipeline/merge_gate.py:128-146"
  - id: F004
    severity: note
    category: performance-resource
    summary: "Ctrl-C may not stop a running check command"
    location: "src/squadron/pipeline/actions/checks.py#ChecksAction.execute"
  - id: F005
    severity: note
    category: architectural-decay
    summary: "`_review` and `branch_ops.py` have grown well past the size guideline"
    location: "src/squadron/pipeline/actions/review.py#ReviewAction._review"
  - id: F006
    severity: pass
    category: correctness
    summary: "The four findings in the saved slice 204 code review are addressed"
    location: "src/squadron/review/repeat_review.py:18-41"
---

# Review: code — slice 204

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 6 findings | $2.3822 |

## Findings

### [CONCERN] Proof for an already-merged branch is lost when any later check run overwrites the record

`merged_branch_problems` re-runs the whole gate for a branch that is already merged. That includes `_checks_problems` (`merge_gate.py:150-158`), which reads the worktree's only check record. `write_record` (`checks.py:159-166`) overwrites that file on every run.

So a slice that was reviewed, checked and merged correctly fails with "merged into main without proof" once checks have run on different code. Both `sq _branch update` (`branch_update.py:71`) and `sq _branch merge` (`branch_ops.py:373`) take this path. Two ways to get there:

- **Resume after a kill.** A run is killed just after its merge. Another slice's checks run in the same worktree before the run is resumed.
- **Prompt-only mode.** `update` reports "already merged" and leaves the checkout on the target. The harness still runs `sq _checks` (`commands/sq/run.md:125-127`), because `checks_run.py` has no already-merged skip. That records the target's tree. If the target has gained other code since the merge, `merge` then fails. The pipeline's `checks` action avoids this through `branch_already_merged`.

The error says to run `sq _checks`. Running it on the target, where the command leaves you, records the wrong tree again.

**Fix:** keep check records per tree, so a later run does not erase earlier proof. Also tell `run.md` to skip `sq _checks` when `update` says the branch is already merged.

**Test gap:** `test_with_proof_it_ends_on_the_target` moves the target on but never runs checks again. Add a case that does.

Reviewer: sonnet-high

### [NOTE] A slice can change its own check commands without any reviewer seeing it

The first whole-slice review hides `*.toml` (`code.yaml`) but still records a tree that vouches for those files. The gate reads `checks.commands` from the slice branch's `.squadron.toml`. So an implement step that removes or weakens a command before the first review merges with that change unreviewed. The same applies to lint and test settings in `pyproject.toml`.

Design D1 chooses this for hidden files in general. D3's assurance that changes to `.squadron.toml` are reviewed only covers changes made after a review. If that is not what you intend, show `.squadron.toml` in every review.

Reviewer: sonnet-high

### [NOTE] The already-merged check in `update` accepts an `UNKNOWN` review as proof

`_review_problems` reads `reviewed_tree` directly instead of using `vouched_tree`. With `accept=None`, an unaccepted `UNKNOWN` review therefore raises no problem, although `vouched_tree` says such a review vouches for nothing. In a pipeline, the later `merge` step still refuses on the verdict. A lone `sq _branch update` reports the branch as merged without complaint. Using `vouched_tree` here would make the two agree.

Reviewer: sonnet-high

### [NOTE] Ctrl-C may not stop a running check command

The commands run in a worker thread, and `SubprocessRunner` starts each child in its own session (`process_runner.py:143`). A terminal SIGINT should therefore not reach the test suite. The run would wait for the thread, up to `checks.timeout_s` (1800 s) per command, and a forced exit could leave the suite running. I inferred this and did not reproduce it. It is worth one manual try with a long `sleep` as a check command.

Reviewer: sonnet-high

### [NOTE] `_review` and `branch_ops.py` have grown well past the size guideline

`_review` is now about 160 lines, against a guideline of about 50, with interleaved branches for round scope, template swapping and tree recording. `branch_ops.py` is 564 lines, against about 300.

The test for "this review covers the whole slice" (code template, no `diff` or `files` of its own) is also written twice: `review_rounds.py:244-247` and `review_unreviewed.py:135-138`. Those two must stay in step, so one shared predicate would help. Moving the round planning and template choice out of `_review` would shorten it.

Reviewer: sonnet-high

### [PASS] The four findings in the saved slice 204 code review are addressed

The saved review file records `FAIL`, and the current code handles each of its findings:

- **F001, hidden files in repeat reviews:** `template_for_whole_slice` now covers this, in both the pipeline action and `sq review code`.
- **F002, `UNKNOWN` reviews:** `vouched_tree` now rejects them when planning the next review.
- **F003, discarding a conflict resolution:** `_is_automatic_merge` now guards the abort.
- **F004, wrong recovery advice:** `require_clean_tree` now takes the recovery text from its caller.

Reviewer: sonnet-high

### Run Digest

- Response length: 4907 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 63
- Tokens — prompt / cached / cache write / completion / reasoning: 5534929 / 5190793 / 344098 / 40423 / not computed
- Duration: 274.0 s
- Cost: $2.38
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
