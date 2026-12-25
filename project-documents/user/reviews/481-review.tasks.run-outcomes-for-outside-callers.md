---
docType: review
layer: project
reviewType: tasks
slice: run-outcomes-for-outside-callers
conventionsSource: none
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/tasks/481-tasks.run-outcomes-for-outside-callers.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261225
dateUpdated: 20261225
reviewedSha: b73fb5b76a9d2c7be229f9355c8e9ab7c7c4cc05
reviewedBlob: f96b8d5694b7ed5f21cf39732888e73bebde56bc
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 85
injected:
  - key: input
    path: "project-documents/user/tasks/481-tasks.run-outcomes-for-outside-callers.md"
    chars: 34766
    sha256: 44933e252756116ce58f4ddf4ac7c56c92d607196d2dffc53c4d5db52303a3ec
    whole: true
  - key: against
    path: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md"
    chars: 36196
    sha256: 7f24b5f4af448af8f9fc84796bb81c19746638eb376596fac9f7a702c96de78a
    whole: true
filesRead:
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/pipeline/state.py"
  - "src/squadron/pipeline/run_outcome.py"
  - "src/squadron/pipeline/run_listing.py"
  - "src/squadron/pipeline/run_prune.py"
  - "src/squadron/cli/commands/runs.py"
  - "src/squadron/pipeline/loader.py"
  - "src/squadron/cli/commands/pipelines.py"
  - "src/squadron/pipeline/pause_hook.py"
  - "src/squadron/pipeline/run_observer.py"
  - "src/squadron/review/git_utils.py"
  - "src/squadron/cli/commands/review_revise.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/cli/commands/run_producer_only.py"
  - "src/squadron/pipeline/until.py"
  - "src/squadron/cli/commands/run_directory.py"
  - "tests/load/test_usage_reader_loop.py"
  - "tests/cli/commands/test_run.py"
  - "src/squadron/cli/run_views.py"
  - "src/squadron/config/manager.py"
  - "tests/pipeline/test_run_listing.py"
  - "src/squadron/pipeline/steps/loop.py"
searches:
  - "grep sq run --resume \\{|--resume unknown|resume unknown|--resume \\{ in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files src/squadron/pipeline/{run_outcome,run_listing,run_prune,run_observer,pause_hook,pause_kind,run_resume,run_project,producer_only,loader,pipeline_listing,resume_command,models,classification,executor,state}.py in /Users/manta/source/repos/manta/squadron"
  - "list_files src/squadron/cli/{commands/run.py,commands/runs.py,commands/pipelines.py,commands/run_producer_only.py,commands/run_directory.py,commands/review_revise.py,run_views.py,run_recovery.py} in /Users/manta/source/repos/manta/squadron"
  - "grep LazySessionConnectError|\"unknown\"|STATE_READ_ERRORS|_display_recovery|_command_line|_parent_conflict_text|_not_converging_text|_counts_table|_document_line|_held_pause_text|_parent_conflict\\b|_not_converging\\b|_agent_question|_finish_run|def _run_pipeline|def _run_pipeline_sdk|def _load_run_definiti\u2026 in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^class |^def |^    def |^[A-Z_]+ = |SCHEMA_VERSION|working_directory|pipeline_path|on_pause|has_pause|project_root in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep [\"']required[\"'] in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep REQUIRED_PARAM|project_pipelines_dir|checkout_root|run_checkout_root|narrow_for_run|load_named_pipeline|resume_options|unfinished_pause|pause_kind|run_resume|run_project|pipeline_listing|resume_command|run_recovery in /Users/manta/source/repos/manta/squadron"
  - "grep params|default in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/schema.py"
  - "grep RESUME_PROBLEM_MARKERS|pipeline unavailable|def |ResumeProblem|unavailable|max_rounds|\\.resume\\b|DefinitionLoader|checkpoint_document|list_run_summaries in /Users/manta/source/repos/manta/squadron/src/squadron/cli/run_views.py"
  - "grep checkpoint_document|run_outcome\\(|list_run_summaries\\(|DefinitionLoader|DefinitionCache|plan_prune\\(|checkpoint_kind|usage_limit_resets_at|_failure\\(|CheckpointKind|narrow_for_params|run_listing import|run_outcome import|from squadron.pipeline.run_listing|from squadron.pipeline.run_outcome in /Users/manta/source/repos/manta/squadron"
  - "grep checkpoint_document|run_outcome\\(|list_run_summaries\\(|DefinitionLoader|DefinitionCache|plan_prune\\(|checkpoint_kind|usage_limit_resets_at|_failure\\(|CheckpointKind|from squadron\\.pipeline\\.run_outcome import|from squadron\\.pipeline\\.run_listing import|narrow_for_params|_agent_question in /Users/manta/source/repos/manta/squadron/src"
  - "grep checkpoint_document|run_outcome\\(|list_run_summaries\\(|DefinitionLoader|DefinitionCache|plan_prune\\(|checkpoint_kind|usage_limit_resets_at|_failure\\(|CheckpointKind|from squadron\\.pipeline\\.run_outcome import|from squadron\\.pipeline\\.run_listing import|narrow_for_params|_agent_question|_max_rounds|_\u2026 in /Users/manta/source/repos/manta/squadron/tests"
  - "grep checkpoint_document|run_outcome\\(|list_run_summaries\\(|DefinitionLoader|DefinitionCache|plan_prune\\(|checkpoint_kind|usage_limit_resets_at|from squadron\\.pipeline\\.run_outcome import|from squadron\\.pipeline\\.run_listing import|narrow_for_params|_max_rounds|_checkpoint_kind|_paused_step|from squadron\u2026 in /Users/manta/source/repos/manta/squadron/tests"
  - "list_files tests/{load,docs,pipeline/test_run_outcome.py,pipeline/test_run_listing.py,pipeline/test_run_prune.py,cli/test_run.py,cli/commands/test_run.py,cli/test_run_pipeline.py,cli/test_run_views.py,cli/test_runs_command.py,cli/test_run_pause_hook.py,cli/commands/test_run_pause_hook.py,cli/commands/test_run_\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep def test_running_rows_load_no_definition_or_report|def test_io_is_bounded_per_pipeline_and_per_batch_run|def test_unavailable_has_one_entry_per_pipeline|ResumeProblem|set\\(|== \\{|keys|DefinitionCache|list_run_summaries\\(|load_definition|lambda|def test_\\w+ in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_run_listing.py"
  - "grep keys|== \\{|set\\(|def test_\\w+|list_run_summaries|load_pipeline|\"working_directory\"|\"checkpoint\" in /Users/manta/source/repos/manta/squadron/tests/cli/test_runs_command.py"
  - "grep def get_config|def _load|tomllib|TOMLDecodeError|raise |except |def _project_config|cwd in /Users/manta/source/repos/manta/squadron/src/squadron/config/manager.py"
  - "grep def find_git_root|def run_git|def _git|git rev-parse|--show-toplevel|def \\w+|subprocess|return None|FileNotFoundError|OSError in /Users/manta/source/repos/manta/squadron/src/squadron/review/git_utils.py"
  - "grep init_run\\(|_handle_prompt_only_init|working_directory=|observer\\(|record_step_completed\\(|CheckpointState\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep unknown|LazySessionConnectError|Resume with|Run state saved|sq run --resume in /Users/manta/source/repos/manta/squadron/tests/cli/commands/test_run_pipeline_lazy.py"
  - "grep def test_\\w+ in /Users/manta/source/repos/manta/squadron/tests/cli/commands/test_run.py"
  - "grep ^def |^class |^[A-Z_]+ =  in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/producer_only.py"
  - "grep ^def |^class |^[A-Z_]+ = |^from |^import  in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run_producer_only.py"
  - "grep narrow_until_for_params|class UntilError|class ProducerOnlyError|def apply_until|def apply_producer_only in /Users/manta/source/repos/manta/squadron/src"
  - "grep run_directory|enter_run_directory|chdir|_move_to_run|recorded in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "list_files {docs/COMMANDS.md,docs/PIPELINES.md,CHANGELOG.md,tests/docs/*.py,tests/load/*.py,tests/load/**,.github/workflows/*.yml,.github/workflows/*.yaml,pyproject.toml} in /Users/manta/source/repos/manta/squadron"
  - "grep pytest|testpaths|ignore|load|markers|--ignore in /Users/manta/source/repos/manta/squadron/.github/workflows"
  - "grep \\[tool\\.pytest|addopts|testpaths|markers|norecursedirs|load|timeout|filterwarnings|\\[tool\\.ruff|\\[tool\\.pyright|include|exclude in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep Starting a command when a run pauses|<pipeline unavailable>|<no unfinished step>|Resume with|Answer with|Retry flagged|Unreleased|--json|sq pipelines|max_rounds|on_pause_command|--project in /Users/manta/source/repos/manta/squadron"
  - "grep _display_result\\(|_display_recovery\\(|_finish_run\\(|from tests\\.|import pause_support|from \\.\\w+ import|conftest in /Users/manta/source/repos/manta/squadron"
  - "list_files tests/{pipeline/test_run_resume.py,pipeline/test_pause_kind.py,pipeline/test_resume_command.py,pipeline/pause_support.py,pipeline/test_run_project.py,pipeline/test_pipeline_listing.py,cli/test_run_recovery.py,pipeline/__init__.py,cli/__init__.py,tests/__init__.py,cli/commands/__init__.py} in /Users/manta/source/repos/manta/squadron"
  - "grep start_pause_command|cli\\.commands\\.run\\.(load_pipeline|StateManager|_run_pipeline|_run_pipeline_sdk|_finish_run|narrow_for_params)|cli\\.commands\\.run_producer_only|run_listing\\.(load_pipeline|DefinitionLoader)|run_outcome\\.load_pipeline|mock_load|patch\\(\\\"squadron\\.pipeline\\.loader in /Users/manta/source/repos/manta/squadron/tests"
  - "grep awaits_human|AWAITS_HUMAN|BLOCKED in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep reason=|error=|pauses_run|def _pause|PAUSED,|status=ExecutionStatus.PAUSED in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep ^def _\\w+|^class \\w+|record_step_completed|working_directory|def test_\\w+ in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_run_outcome.py"
  - "grep \"--run-id\"|run_id: str \\| None = typer\\.Option|on_pause_command|ON_PAUSE_COMMAND_KEY = in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep params|coerce|strict|model_config|ConfigDict in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/schema.py"
  - "grep checkpoint_document|run_outcome\\(|list_run_summaries\\(|DefinitionLoader|DefinitionCache|plan_prune\\(|checkpoint_kind|usage_limit_resets_at|from squadron\\.pipeline\\.run_outcome import|from squadron\\.pipeline\\.run_listing import|narrow_for_params|_max_rounds|_checkpoint_kind|_paused_step in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def _decisions_pending|^from squadron\\.pipeline\\.executor import|^from squadron\\.pipeline\\.executor|import executor in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^params:|^  \\w+:.*$|required in /Users/manta/source/repos/manta/squadron/src/squadron/data/pipelines/P4.yaml"
  - "grep run --resume|--resume \\{|resume \\{ in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep resume|end of (the )?run|ends paused|Resume with|Answer in /Users/manta/source/repos/manta/squadron/docs/PIPELINES.md"
  - "grep review\\.pass|\"until\"|UNTIL_KEY|until.*review in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/steps/loop.py"
  - "grep from rich import|from rich\\.console import|Console\\(|soft_wrap in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep ^from rich|^import rich|rprint as in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
sectionsInDocument: 21
sectionsCovered: 21
effort: xhigh
turns: 86
promptTokens: 9900118
cachedTokens: 9572415
cacheWriteTokens: 327593
completionTokens: 178296
durationSeconds: 723.8
costUsd: 1.131617
costBasis: provider
runId: run-20261225-tasks-plan-480b
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: sequencing
    summary: "Task 8's commit leaves a failing listing test; its fix is in Task 10"
    location: "tests/pipeline/test_run_listing.py:486"
  - id: F002
    severity: concern
    category: existing-code
    summary: "On the implicit-resume path, `_finish_run()` gets the shell's pipeline, not the run's"
    location: "src/squadron/cli/commands/run.py:1783"
  - id: F003
    severity: concern
    category: contract
    summary: "Options are offered for runs whose recorded directory is gone, but `sq run --resume` refuses them"
    location: "src/squadron/cli/commands/run_directory.py:37"
  - id: F004
    severity: concern
    category: sequencing
    summary: "A kill between the pause and the hook start leaves a state no command continues"
    location: "src/squadron/cli/commands/run.py:792"
  - id: F005
    severity: concern
    category: correctness
    summary: "\"Never wrapped\" option lines have no mechanism and will wrap at 80 columns when piped"
    location: "src/squadron/cli/commands/run.py:824"
  - id: F006
    severity: concern
    category: proportionality
    summary: "Task 8 is too large for one task"
    location: "project-documents/user/tasks/481-tasks.run-outcomes-for-outside-callers.md"
  - id: F007
    severity: concern
    category: proportionality
    summary: "The task file is overweight; several tasks should be merged"
    location: "project-documents/user/tasks/481-tasks.run-outcomes-for-outside-callers.md"
  - id: F008
    severity: note
    category: cross-reference
    summary: "Task 8.4 cites the wrong task for the resume point"
    location: "project-documents/user/tasks/481-tasks.run-outcomes-for-outside-callers.md"
  - id: F009
    severity: note
    category: scope
    summary: "Task 3.2 does not list the `DefinitionLoader` move it describes"
    location: "src/squadron/pipeline/run_outcome.py:41"
  - id: F010
    severity: note
    category: error-handling
    summary: "A missing `--until` step logs a warning for each affected run on every listing"
    location: "src/squadron/pipeline/until.py:39"
  - id: F011
    severity: note
    category: verification
    summary: "The walkthrough writes into the user's real runs directory"
    location: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md:517"
  - id: F012
    severity: note
    category: verification
    summary: "The CI-gated timing check leaves out the start-up time the NFR includes"
    location: "project-documents/user/tasks/481-tasks.run-outcomes-for-outside-callers.md"
  - id: F013
    severity: note
    category: scope
    summary: "Task 19.2 adds edits the design does not list"
    location: "docs/PIPELINES.md:1443"
  - id: F014
    severity: note
    category: source-control
    summary: "Uncommitted DEVLOG.md edits would go into the slice commits"
    location: "DEVLOG.md"
  - id: F015
    severity: pass
    category: coverage
    summary: "Every design success criterion and Test Cases line has a task"
    location: "project-documents/user/tasks/481-tasks.run-outcomes-for-outside-callers.md"
  - id: F016
    severity: pass
    category: verification
    summary: "The timing NFR has a load test, and CI runs it"
    location: ".github/workflows/ci.yml:38"
  - id: F017
    severity: pass
    category: existing-code
    summary: "The message list in Task 1.2 is complete"
    location: "src/squadron/pipeline/executor.py:476"
  - id: F018
    severity: pass
    category: process
    summary: "No step merges, pushes, opens a PR, or waits on a person"
    location: "project-documents/user/tasks/481-tasks.run-outcomes-for-outside-callers.md"
---

# Review: tasks — slice 481

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Task 8's commit leaves a failing listing test; its fix is in Task 10

Task 8.2 (line 170) makes orphaned running runs resolve like failed ones, so `list_run_summaries()` starts calling the loader for them. `test_running_rows_load_no_definition_or_report` asserts `loader.calls == []` for an orphaned run of a missing pipeline, so it fails once Task 8 is done. The file updates it only in Task 10.2 (line 219), after Task 8's commit (line 189). Line 48 requires the touched area's tests to pass at the end of each task, so Task 8 breaks that. Move the test change into Task 8.

### [CONCERN] On the implicit-resume path, `_finish_run()` gets the shell's pipeline, not the run's

Task 12.1 (line 244) says `_finish_run()` takes "the run's definition, which run() has already loaded on all three paths". On the implicit path that is false. `definition` there comes from `load_pipeline(pipeline)` for the name typed in the shell (run.py:1720), and the same definition picks the resume step at run.py:1740. `find_matching_run()` (state.py:912-924) matches by name and params in any directory, so the matched run may belong to another checkout. The options then come from a different copy of the pipeline than `sq runs wait` uses (D8), which breaks the first functional criterion. In the implicit branch, load the matched run with `load_run_definition(match, unrecorded_directory=Path.cwd())` (Task 5.2) and use it for both the step and `_finish_run()`.

### [CONCERN] Options are offered for runs whose recorded directory is gone, but `sq run --resume` refuses them

`enter_run_directory()` exits 1 with "which no longer exists" when the recorded directory is gone. It runs for every `--resume` (run.py:1514-1517). Tasks 6.2 and 7.1, and Context Summary line 40, fall back to the shell's directory for such runs, so `sq runs wait --json` and the listing still return `resume_options` whose `command` will fail. The design says an option's command "works from any directory" (design lines 349-350), which holds only while the recorded directory exists. Decide the behavior in the file: null `resume_options` when the recorded directory is gone, keeping the fallback for prune and the pipeline lookup, or name a change to `enter_run_directory`. No test in Task 6.3 or 7.4 covers this case.

### [CONCERN] A kill between the pause and the hook start leaves a state no command continues

Task 13.2 writes `has_pause_command: true` with the pause (line 267). Task 13.3 starts the command later, in `_finish_run()` (lines 271-272; run.py:792-793). If the process dies in between, the saved run is paused, reads `has_pause_command: true`, and no handler ever starts. The design's recovery is for an agent to tell the Project Manager (design lines 283-287). No command in the plan ends this state: `sq runs wait` starts nothing, and `sq run --resume` does not start the hook for a pause it has not made. Name the command that ends this state, or state the window as an accepted limit in D6 with the agent's action spelled out.

### [CONCERN] "Never wrapped" option lines have no mechanism and will wrap at 80 columns when piped

Task 11.2 (line 230) requires one unwrapped line per option, and the design (line 224) says that is so a command can be copied from piped output. run.py prints through rich's `print` (run.py:20), which wraps at the console width, 80 columns when output is not a terminal. The plan names no mechanism. The project's existing pattern for command output is `Console(soft_wrap=True)` (`auth.py:27-29`, `doctor.py:47`). Name it in Task 11.2. The test in Task 11.3 (line 239) should use a non-terminal console at the default width, so it checks the piped case.

### [CONCERN] Task 8 is too large for one task

Task 8 (lines 165-189) combines the unfinished-pause helper and the orphan resolution (8.1-8.2), the option types (8.3), an 11-row table (8.4), and eight test groups (8.5). Split it: 8a is 8.1 and 8.2 with the listing test fix from the first finding, and 8b is 8.3 to 8.5. This also gives the orphan change its own commit that stays green.

### [CONCERN] The task file is overweight; several tasks should be merged

Twenty tasks and about 120 checkboxes for this slice. Cut or merge:
- Merge Task 14 into Task 13. Task 13 has no tests of its own and Task 14 has no code of its own; they already share one commit.
- Merge Task 17 into Task 18. They build one JSON shape and share one commit.
- Drop 19.4. `uv run pytest` in Task 20.1 already runs `tests/docs/`.
- Fold 4.2 into Task 8.5. Its per-kind check repeats what 8.5 requires, and `test_run_outcome.py` already tests `checkpoint_kind()` per kind.

Keep Task 4 as it is, since Tasks 8 and 9 use its helper.

### [NOTE] Task 8.4 cites the wrong task for the resume point

Line 174 says `resume` is "the `ResumePoint | None` that 7.2 found". Task 7.2 is about loading each pipeline once. The resume point comes from `resolve_resume()` (Task 7.1, changed in 8.2). Change "7.2" to "8.2".

### [NOTE] Task 3.2 does not list the `DefinitionLoader` move it describes

Line 90 says "`DefinitionLoader` is defined only here; the copy in `run_outcome.py` goes", but the move list in line 89 omits `DefinitionLoader`, and "here" means `run_resume.py`. Add it to the list. Task 6.2 needs the type importable from `run_resume.py` by `run_outcome.py`, and `run_outcome.py` should not define it.

### [NOTE] A missing `--until` step logs a warning for each affected run on every listing

`until_definition()` logs a WARNING whenever the named step is missing. Tasks 5.2 and 7.1 route the listing and `wait` through it, so every affected run logs a warning on each command. Task 9.2 (line 200) says the listing must not warn about each unavailable run. The warning is consistent with the other per-run problem warnings, so state in Task 9.2 that it is intended.

### [NOTE] The walkthrough writes into the user's real runs directory

Walkthrough steps 2 to 7 create runs in `~/.config/squadron/runs`, and step 5 rewrites a file there (line 517). Task 20.3 (line 380) requires a temporary HOME so the user's directory is not touched. Task 20.2 should use a temporary HOME too. If it does not, say that step 8 removes the three demo runs.

### [NOTE] The CI-gated timing check leaves out the start-up time the NFR includes

Task 10.3 (lines 221-222) times the calls in-process through the test runner, so the CI check excludes process start-up. The design (lines 438-439) says start-up is most of today's 0.8 s for `wait`. Task 20.3 measures the whole process once, outside CI. A start-up regression, such as heavy new imports in this slice, would pass CI. Either time a subprocess in `tests/load/` or state the gap.

### [NOTE] Task 19.2 adds edits the design does not list

The design (line 62) limits `docs/PIPELINES.md` to its list of markers and the end-of-run text. Task 19.2 also edits "Starting a command when a run pauses" (line 365), which fits D6 and should stay. It also adds `--project` to example commands (line 364), which the design does not mention. Drop that edit or name the examples it changes.

### [NOTE] Uncommitted DEVLOG.md edits would go into the slice commits

At the start, `git status` shows `DEVLOG.md` modified and not committed. Task 20.5 appends to it, and the slice commits stage from the project root. Those commits would carry the user's uncommitted DEVLOG edits. Stage only the slice's own paths.

### [PASS] Every design success criterion and Test Cases line has a task

Each Test Cases line (design 555-596) and each functional and technical criterion (design 410-445) maps to a task item. For example: the agreement test (12.4, line 252), the BLOCKED message (9.3, line 203), the `--project` cases (16.4, lines 324-326), the `pipelines --cwd` case (18.4, line 348), and the broken-config case (14.3, line 283). I found no gap.

### [PASS] The timing NFR has a load test, and CI runs it

Task 10.3 adds `tests/load/test_run_outcome_latency.py`. CI runs `uv run pytest` (ci.yml:38). `pyproject.toml` sets `testpaths = ["tests"]` and excludes only `live_docker`, so the new file runs in CI without a change to the workflow.

### [PASS] The message list in Task 1.2 is complete

A search for `run --resume {` finds the messages Task 1.2 names (executor.py:476, prompt_renderer.py:344 and 354, cf_op.py:185, blocked_tasks.py:91, run.py:585, 1710, 1780) and the end-of-run lines that Task 12.3 removes (run.py:811-851). Help text and `<run-id>` placeholders stay as the plan says.

### [PASS] No step merges, pushes, opens a PR, or waits on a person

I found no merge, push, pull-request, or hand-off step. Task 20.5's DEVLOG entry is an agent step.

### Run Digest

- Response length: 21111 chars
- Response is newline-free: no
- Tool calls made: 85
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 86
- Tokens — prompt / cached / cache write / completion / reasoning: 9900118 / 9572415 / 327593 / 178296 / not computed
- Duration: 723.8 s
- Cost: $1.13 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 18
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 18
- Finding-shaped matches — surviving validation: 18

## Resolution

Task numbers are those after this revision (19 tasks).

- **Finding 1 (concern), fixed:** the change to `test_running_rows_load_no_definition_or_report` moved from the listing task to Task 8.3, the task that makes orphaned runs resolve.
- **Finding 2 (concern), fixed:** `_finish_run()` and `print_recovery()` no longer take a definition. They load the run's own pipeline with `load_run_definition()`, as `run_outcome()` does (Tasks 12.2 and 13.1, design D3). Task 13.4 tests a matched run of another checkout. The step an implicit resume starts at still comes from the shell's pipeline, because that is the pipeline it executes.
- **Finding 3 (concern), fixed:** a run that has a resume point but whose recorded directory is gone gets the new `ResumeProblem` `directory_gone`, so its options are `null` (Task 7.1, design D8). The fallback to the shell's directory stays for the pipeline lookup and for prune. Tested in Tasks 7.4 and 10.3.
- **Finding 4 (concern), intended:** no change. `sq run --resume` continues such a run, and `resume_options` lists the commands. D6, "A command that does not start", already accepts this window and says what an agent does: it tells the Project Manager when the pause is still there at a later check.
- **Finding 5 (concern), fixed:** Task 12.2 names `print_lines()` in `cli/run_views.py`, which prints with `soft_wrap=True`. Task 12.3 tests a command longer than 80 columns with the output not a terminal.
- **Finding 6 (concern), fixed:** split into Task 8 (where an orphaned run resumes, with the listing test of finding 1) and Task 9 (the options), each with its own commit marker.
- **Finding 7 (concern), fixed:** the pause-command tests are merged into Task 14 and the two pipelines tasks into Task 17. The separate run of `tests/docs/` is dropped, and the per-kind check of the test support is folded into Task 9.3.
- **Finding 8 (note), fixed:** Task 9.2 names `resolve_resume()` instead of a task number.
- **Finding 9 (note), rejected:** Task 3.2 already says that `DefinitionLoader` is defined only in `run_resume.py` and that the copy in `run_outcome.py` goes.
- **Finding 10 (note), rejected:** it asks only for a sentence saying the warning is intended. No material is added for a note.
- **Finding 11 (note), rejected:** step 8 of the walkthrough removes the three demo runs, and Task 19.2 checks that it did.
- **Finding 12 (note), rejected:** Task 11.3 already says that start-up is left out and is measured in Task 19.3.
- **Finding 13 (note), fixed:** the edit that added `--project` to the example commands of `docs/PIPELINES.md` is removed.
- **Finding 14 (note), rejected:** the DEVLOG edits were this slice's own planning entry, and they are now committed.
- **Findings 15 to 18 (pass):** no change needed.
