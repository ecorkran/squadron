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
reviewedSha: d9a96b80914588aba030375c68c947e2f5540991
reviewedBlob: 455b80533dbdd4b652e1794d0ad72598516067d1
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 96
injected:
  - key: input
    path: "project-documents/user/tasks/481-tasks.run-outcomes-for-outside-callers.md"
    chars: 32857
    sha256: 787fe323bec1a7ee23c65928359a2fb05665b2b73e8f5434c4b3be7b14278d9c
    whole: true
  - key: against
    path: "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md"
    chars: 35662
    sha256: 987593feadcc67a4b1f445d687f157e74ac1782b8f23dda0336ada8a87739b27
    whole: true
filesRead:
  - "tests/load/test_slice_runner_concurrency.py"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/cli/commands/review_revise.py"
  - "src/squadron/cli/commands/run_directory.py"
  - "src/squadron/cli/commands/run_item.py"
  - "src/squadron/pipeline/pause_hook.py"
  - "src/squadron/pipeline/state.py"
  - "src/squadron/pipeline/run_outcome.py"
  - "src/squadron/pipeline/executor.py"
  - "src/squadron/pipeline/run_listing.py"
  - "tests/pipeline/test_run_listing.py"
  - "src/squadron/pipeline/loader.py"
  - "src/squadron/cli/commands/run_producer_only.py"
  - "src/squadron/cli/commands/runs.py"
  - "src/squadron/pipeline/run_prune.py"
  - "src/squadron/cli/run_views.py"
  - "src/squadron/cli/commands/pipelines.py"
  - "src/squadron/review/git_utils.py"
  - "docs/PIPELINES.md"
  - "src/squadron/config/manager.py"
  - "src/squadron/data/pipelines/P4.yaml"
  - "src/squadron/events/builtin/blocked_tasks.py"
  - "docs/COMMANDS.md"
searches:
  - "grep sq run --resume \\{|sq run --resume \\{ in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep \"required\"|'required' in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep narrow_for_params|run_outcome\\(|list_run_summaries\\(|checkpoint_document\\(|plan_prune\\(|DefinitionLoader|load_pipeline\\(|RunLiveness in /Users/manta/source/repos/manta/squadron"
  - "list_files {src/squadron/pipeline/pause_kind.py,src/squadron/pipeline/run_resume.py,src/squadron/pipeline/resume_command.py,src/squadron/cli/run_recovery.py,src/squadron/pipeline/run_project.py,src/squadron/pipeline/pipeline_listing.py,tests/load/*,tests/docs/*,tests/review/test_git_utils.py,tests/pipeline/tes\u2026 in /Users/manta/source/repos/manta/squadron"
  - "grep ^def |^async def |_run_pipeline_sdk\\(|_run_pipeline\\(|_finish_run\\(|_handle_prompt_only_init|init_run\\(|_load_run_definition\\(|_display_recovery\\(|_display_result\\(|paused_on_parent_conflict|paused_not_converging|no.pause.hook|--flagged|--item|narrow_for|_agent_question|_parent_conflict\\b|_not_conve\u2026 in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run.py"
  - "grep init_run\\(|find_git_root|checkout_root|RunState\\(|working_directory|project_root in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep load|pytest|testpaths|addopts|ignore|marker in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep tests/load|pytest in /Users/manta/source/repos/manta/squadron/.github"
  - "grep _display_result\\(|_finish_run\\(|_display_recovery\\(|def handle_flagged_resume|def handle_item_resume|StateManager\\(runs_dir=runs_dir\\)\\.init_run|run_directory|move_to_recorded|def apply_producer_only|def apply_until|def check_code_branch in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep SCHEMA_VERSION|class CheckpointState|class RunState|def observer|def record_step_completed|def init_run|def finalize|def load\\b|def _write|os\\.replace|def save|pipeline_path|load_target|producer_only:|until|class StateManager|def first_unfinished_step|def find_matching_run in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep class |def |record_step_completed|observer in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_observer.py"
  - "grep def get_config|def _read|tomllib|UnicodeDecodeError|OSError|except|raise in /Users/manta/source/repos/manta/squadron/src/squadron/config/manager.py"
  - "grep CheckpointState\\(|\\.checkpoint = |def _append_step|def _maybe_record|def _save\\b|def _save\\(|paused_at= in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def |import in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_outcome.py"
  - "grep ^def |^class |^[A-Z_]+ = |^from |^import |DefinitionLoader in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/run_listing.py"
  - "grep reason=|CHECKPOINT_REASON|\"checkpoint\" in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep mark_paused|paused_on|record_step_completed|observer\\(|\\.observer\\b in /Users/manta/source/repos/manta/squadron"
  - "grep awaits_human|StepStatus\\.PAUSED|ExecutionStatus\\.PAUSED|error= in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep awaits_human|BLOCKED in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep def test_running_rows_load_no_definition_or_report|def test_io_is_bounded_per_pipeline_and_per_batch_run|def test_unavailable_has_one_entry_per_pipeline|RESUMABLE_STATUSES\\s*=|RUNNING_STATUS\\s*=|RESUME_PROBLEM_MARKERS|def _project_dir|def load_pipeline|def discover_pipelines|def resolve_pipeline|def\u2026 in /Users/manta/source/repos/manta/squadron/src"
  - "grep def test_running_rows_load_no_definition_or_report|def test_io_is_bounded_per_pipeline_and_per_batch_run|def test_unavailable_has_one_entry_per_pipeline|max_rounds|pipeline unavailable|unavailable in /Users/manta/source/repos/manta/squadron/tests"
  - "grep from squadron\\.pipeline\\.run_outcome import|from squadron\\.pipeline\\.run_listing import|from squadron\\.cli\\.commands\\.run_producer_only import|from squadron\\.benchmark\\.(pause_answer|replay_one|replay_outcome) import|import squadron\\.pipeline\\.run_(outcome|listing) in /Users/manta/source/repos/manta/squadron"
  - "grep run_outcome|run_listing|checkpoint_kind|CheckpointKind|resume|pause_kind|narrow_for_params in /Users/manta/source/repos/manta/squadron/tests/cli/test_install_commands.py"
  - "grep run_outcome|run_listing|checkpoint_kind|CheckpointKind|resume|pause_kind|narrow_for_params|sq run --resume in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def test_running_rows_load_no_definition_or_report|def test_io_is_bounded_per_pipeline_and_per_batch_run|def test_unavailable_has_one_entry_per_pipeline|max_rounds|pipeline unavailable|PIPELINE_UNAVAILABLE|list_run_summaries\\(|run_outcome\\( in /Users/manta/source/repos/manta/squadron/tests"
  - "grep narrow_for_params|run_producer_only|from squadron\\.pipeline\\.producer_only import|producer_only import in /Users/manta/source/repos/manta/squadron"
  - "grep def |typer\\.Option|@pipelines_app|@.*\\.command|resolve_pipeline|discover_pipelines|load_pipeline|as_json|--path|--json in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/pipelines.py"
  - "grep params\\s*:|params=|\\.params\\b|\"required\"|REQUIRED in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/loader.py"
  - "grep class PipelineSchema|params:|dict\\[str, (str|object|Any)\\]|param_defaults|StrictStr|coerce|def _validate_params|def to_definition in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep class PipelineSchema|params: dict|params: Dict|def _param_default|default.*str\\(|StrictStr in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline"
  - "grep class PipelineSchema\\(|params: dict\\[str, str\\]|params: dict\\[str, object\\]|params: dict\\[str, Any\\] in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep def run_git|GitRunner|def _run|class GitRunError|raise |except  in /Users/manta/source/repos/manta/squadron/src/squadron/review/git_utils.py"
  - "grep Starting a command when a run pauses|pipeline unavailable|<pipeline unavailable>|^## |^### |Unreleased|on_pause_command|resume_options|sq runs wait|sq runs list|pipelines list|pipelines show in /Users/manta/source/repos/manta/squadron"
  - "grep ^version|^\\[project\\]|version = in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep PIPELINES|COMMANDS|CHANGELOG|def test_ in /Users/manta/source/repos/manta/squadron/tests/docs"
  - "grep Starting a command when a run pauses|<pipeline unavailable>|table of markers|<no unfinished step>|<report unreadable>|sq runs wait|sq runs list|sq pipelines list|sq pipelines show|^## |^###  in /Users/manta/source/repos/manta/squadron/docs"
  - "grep on_pause_command|pause command|unavailable>|no unfinished step|item resume unsupported|marker in /Users/manta/source/repos/manta/squadron/docs"
  - "grep Resume with:|Answer with:|Retry flagged items|Run one more round anyway|Accept the document as is|Accept the last result|Agent is waiting for an answer in /Users/manta/source/repos/manta/squadron"
  - "grep _display_result|_finish_run|_display_recovery|_parent_conflict_text|_not_converging_text|_agent_question|_command_line|_counts_table|_document_line|_held_pause_text|_parent_conflict\\b|_not_converging\\b|StateManager in /Users/manta/source/repos/manta/squadron/tests/cli"
  - "grep Resume with|Answer with|Retry flagged|Run one more round|Accept the document|Start a new run|Over the limit|Review:|Document:|Agent is waiting|--decision accept|resume\\b.*assert|in out|in captured|in result\\.output in /Users/manta/source/repos/manta/squadron/tests"
  - "grep ^def test_|^    def test_ in /Users/manta/source/repos/manta/squadron/tests/cli/commands/test_run.py"
  - "grep def paused_not_converging|def paused_on_parent_conflict|def first_unfinished_step|def unavailable_summary|def unavailable_details|def render_run_listing in /Users/manta/source/repos/manta/squadron/src"
  - "grep HOME|runs_dir|autouse|StateManager in /Users/manta/source/repos/manta/squadron/tests/conftest.py"
  - "grep set\\(doc\\)|set\\(entry|keys\\(\\)\\)|== \\{$|\\.keys\\(\\) ==|\"checkpoint\": None|\"failure\": None|assert set\\(|sorted\\(entry|expected_keys|KEYS|_KEYS in /Users/manta/source/repos/manta/squadron/tests"
  - "grep load_definition|unavailable|PIPELINE_UNAVAILABLE|cwd|chdir|monkeypatch in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_run_prune.py"
  - "grep ^def (_register|_review|_action|_loop_definition|_single|_run|_stalled_step)\\b|^async def (_register|_review|_action|_loop_definition|_single|_run|_stalled_step)\\b|pause_support in /Users/manta/source/repos/manta/squadron/tests"
  - "grep def test_|patch\\(|start_pause_command|_finish_run|on_pause_command in /Users/manta/source/repos/manta/squadron/tests/cli/test_run_pause_hook.py"
  - "list_files **/p4.yaml in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files **/p4*.yaml in /Users/manta/source/repos/manta/squadron"
  - "grep _BUILTIN_DIR\\s*=|_PROJECT_PIPELINES_REL\\s*= in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/loader.py"
  - "list_files **/pipelines/*.yaml in /Users/manta/source/repos/manta/squadron/src/squadron/data"
  - "grep awaits_human|error=|BLOCKED|blocked in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/actions/dispatch.py"
  - "grep working_directory|def begin\\b|def begin\\(|def _listing|def definition_loader|def pause_at|def fail_at|def end\\( in /Users/manta/source/repos/manta/squadron/tests/pipeline"
  - "list_files tests/pipeline/test_loader.py in /Users/manta/source/repos/manta/squadron"
  - "grep def _decisions_pending|pause-hook|no-pause-hook in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep worktree (remove|add|prune) in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep from squadron\\.codehost\\.worktree import|from squadron\\.codehost import worktree|def remove_worktree|def create_worktree|def add_worktree in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep run_outcome\\(|checkpoint_document\\(|working_directory|init_run\\( in /Users/manta/source/repos/manta/squadron/tests/pipeline/test_parent_conflict_loop.py"
  - "grep run_outcome\\(|checkpoint_document\\(|working_directory|init_run\\( in /Users/manta/source/repos/manta/squadron/tests/pipeline"
  - "grep unavailable|max_rounds|--flagged|Retry|retry in /Users/manta/source/repos/manta/squadron/tests/cli"
sectionsInDocument: 20
sectionsCovered: 20
effort: xhigh
turns: 97
promptTokens: 10647934
cachedTokens: 10299659
cacheWriteTokens: 348167
completionTokens: 210052
durationSeconds: 828.9
costUsd: 1.240387
costBasis: provider
runId: run-20261225-tasks-plan-480b
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: proportionality
    summary: "Task 6 is too large to implement as one task"
    location: "project-documents/user/tasks/481-tasks.run-outcomes-for-outside-callers.md:123"
  - id: F002
    severity: concern
    category: behavior
    summary: "A run whose recorded directory is gone is never looked up from the caller's directory, so a default prune deletes its finished run"
    location: "src/squadron/pipeline/run_prune.py:178"
  - id: F003
    severity: concern
    category: code-accuracy
    summary: "The lost-session message cannot print a real run id for a fresh run"
    location: "src/squadron/cli/commands/run.py:581"
  - id: F004
    severity: concern
    category: sequencing
    summary: "`print_recovery()` must not load a pipeline, but no task says how the given definition reaches `resolve_resume()`"
    location: "project-documents/user/tasks/481-tasks.run-outcomes-for-outside-callers.md:219"
  - id: F005
    severity: concern
    category: coverage
    summary: "No task asserts `resume_options` is null for an `--until` run whose step was removed"
    location: "project-documents/user/tasks/481-tasks.run-outcomes-for-outside-callers.md:143"
  - id: F006
    severity: note
    category: scope
    summary: "Task 3.2 leaves `_Resolution` and `_NOTHING_TO_RESUME` behind"
    location: "src/squadron/pipeline/run_listing.py:116"
  - id: F007
    severity: note
    category: test-impact
    summary: "Task 9.2's \"counts unchanged\" needs helper edits that Task 6.1 does not name"
    location: "tests/pipeline/test_run_listing.py:424"
  - id: F008
    severity: note
    category: test-impact
    summary: "Callers of `run_outcome()`'s defaults are only partly named"
    location: "tests/pipeline/test_parent_conflict_loop.py:110"
  - id: F009
    severity: note
    category: coverage
    summary: "`--flagged` is a D6 path with no test"
    location: "project-documents/user/tasks/481-tasks.run-outcomes-for-outside-callers.md:276"
  - id: F010
    severity: note
    category: scope
    summary: "Task 19.2 runs the walkthrough in the user's own runs directory"
    location: "project-documents/user/tasks/481-tasks.run-outcomes-for-outside-callers.md:363"
  - id: F011
    severity: pass
    category: coverage
    summary: "The load test is gated by the existing CI run"
    location: ".github/workflows/ci.yml:38"
  - id: F012
    severity: pass
    category: code-accuracy
    summary: "Task 12.3's five call sites and its item-path rule match the code"
    location: "src/squadron/cli/commands/run.py:1686"
  - id: F013
    severity: pass
    category: code-accuracy
    summary: "The BLOCKED message reaches `checkpoint.message`, and `reason` stays `checkpoint`"
    location: "src/squadron/pipeline/executor.py:1280"
  - id: F014
    severity: pass
    category: code-accuracy
    summary: "The grep criteria and the `\"required\"` sites in Tasks 11.4 and 16 are right"
    location: "src/squadron/cli/commands/run.py:146"
---

# Review: tasks — slice 481

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Task 6 is too large to implement as one task

Task 6 (lines 123–149) has six subtasks and about twenty bullets. It changes the `DefinitionLoader` type (6.1), the `ResumeProblem` members and marker table (6.2), the signatures of `run_outcome()`, `checkpoint_document()`, `list_run_summaries()` and `plan_prune()` with their callers in `runs.py` (6.3), and three test files (6.4–6.6), all in one commit (line 149). Split it. 6a: the loader takes a `RunState`, the cache keys, `plan_prune()` and `sq runs prune`. 6b: the `run_outcome()` and listing signatures, `wait` and `list`, the markers, and the listing and wait tests. Also, `checkpoint_document()`'s signature is set at line 134 and changed again at line 182, so state the final one once. Line 133's "`RunDirectoryUnknownError` leaves the function" should say that `run_outcome()` raises it, as D8 does.

### [CONCERN] A run whose recorded directory is gone is never looked up from the caller's directory, so a default prune deletes its finished run

D8 and Task 5.2 (line 110) use a recorded `working_directory` whenever one exists, and never fall back to the caller's directory when it is gone. Git worktrees are created and removed in `src/squadron/codehost/worktree.py`, so this is a normal case. A completed run whose project pipeline lived in a removed worktree now fails to load. `_consider()` adds `UNAVAILABLE` for any non-live run whose definition does not load (run_prune.py:178–179). `UNAVAILABLE` is a default category (run_prune.py:40–47), and completed runs are not protected (run_prune.py:51–53). So a default `sq runs prune` deletes the run, where today it is kept when the shell's project has the same pipeline. Task 6.6 (line 146) and the CHANGELOG line (line 355) say a default prune keeps such finished runs with no qualifier. Decide the rule: either treat a gone recorded directory as unrecorded and use the shell's directory with a logged warning, or report the run as unplaceable and keep it from default prune. Then add that case to 6.6.

### [CONCERN] The lost-session message cannot print a real run id for a fresh run

Task 1.2 (line 59) lists the lost-session message among the messages that "know the run id". `_run_pipeline_sdk()` sets `_run_id = run_id or "unknown"` (run.py:581). A fresh run reaches it with no `run_id`, because the fresh call at run.py:1789 passes none. So run.py:585 prints `sq run --resume unknown` for every fresh run that loses its session. Task 1.2 keeps that wording and routes it through `resume_command(_run_id)`, which prints the same wrong command. The id is known only inside `_run_pipeline()`, which raises. The task must say how the id reaches the message (for example, by attaching it to the exception) or what the message says instead.

### [CONCERN] `print_recovery()` must not load a pipeline, but no task says how the given definition reaches `resolve_resume()`

Task 10.2 says `print_recovery()` works out the resume point with `resolve_resume()` "on the definition it was given, and loads no pipeline". Task 3.2 keeps `_resolve()`'s `DefinitionCache` argument (`src/squadron/pipeline/run_listing.py:227–229`). Task 7.2 adds a `RunLiveness | None` argument without saying what `print_recovery()` passes. A junior AI either wraps the definition in a cache whose loader ignores its argument, or uses the default cache and loads a pipeline. Name the argument `print_recovery()` passes, and name the callers that pass liveness: `run_outcome()`, the listing's running rows, and `print_recovery()`.

### [CONCERN] No task asserts `resume_options` is null for an `--until` run whose step was removed

The design's test case (slice design lines 562–563) requires `resume_options` to be null, the listing to still print, and a default prune to keep the run. Task 6.5 (line 143) asserts only the `PIPELINE_CHANGED` marker. Task 6.6 (line 146) asserts only the prune. Task 8.3 (line 191) covers only a deleted pipeline file. Add the null assertion to `sq runs wait --json` and to a listing entry. Also say the run must be completed: a failed run is a default prune candidate because FAILED is in `DEFAULT_CATEGORIES` (`run_prune.py:42`), so 6.6 cannot "keep" it.

### [NOTE] Task 3.2 leaves `_Resolution` and `_NOTHING_TO_RESUME` behind

`_resolve()`, `_resolve_step()` and `_resolve_items()` return `_Resolution`, and `_resolve()` returns `_NOTHING_TO_RESUME` (run_listing.py:116–117). Task 3.2 (line 84) does not list either. Add both to the move so `run_resume.py` compiles.

### [NOTE] Task 9.2's "counts unchanged" needs helper edits that Task 6.1 does not name

After Task 6.1 the loader takes a `RunState`. `definition_loader()` (`tests/pipeline/run_listing_support.py:62`) takes a name. `set(load_definition.calls)` at line 424 needs hashable calls, and a pydantic `RunState` is not hashable, so the counting wrapper must record the load target instead. `begin()` (`run_listing_support.py:83`) records no working directory, so `_listing()` (`test_run_listing.py:90`) must pass `unrecorded_directory`, or every run becomes `DIRECTORY_UNKNOWN`. The mechanical-update rule covers these edits. Naming them in 6.1 keeps the implementer from stalling.

### [NOTE] Callers of `run_outcome()`'s defaults are only partly named

`test_parent_conflict_loop.py:110` calls `run_outcome(run_id, PAUSED, sm.load(run_id))` with no loader. Its run comes from `parent_conflict_support.py:148` with no `working_directory`, so after Task 6.3 it raises `RunDirectoryUnknownError`. Task 6.6 (line 147) names only `test_run_outcome.py`. The new required keyword `runs_dir` also reaches `tests/pipeline/test_git_write_timeout.py:65`, `src/squadron/cli/commands/runs.py:111`, and every call in `test_run_outcome.py`. The mechanical-update rule covers them. Name these files in 6.3, and say `runs.py` passes `state_manager.runs_dir`.

### [NOTE] `--flagged` is a D6 path with no test

D6 (slice design lines 265–266) says `--flagged` starts no command even when one is configured. Task 13.4 tests `--item` (line 276) and `--no-pause-hook` (line 274) only. The code already behaves as D6 requires: `handle_flagged_resume` reaches `_run_pipeline_sdk` without `pause_hook` (`src/squadron/cli/commands/run_item.py:144–153`). One more assertion in 13.4 keeps it that way.

### [NOTE] Task 19.2 runs the walkthrough in the user's own runs directory

Walkthrough step 5 (slice design line 514) edits `~/.config/squadron/runs/$id.json`, and steps 2–3 create runs there. Task 19.3 (line 366) keeps the load copies under a temporary `HOME` and never the user's directory, but 19.2 does not say the same. Run 19.2 under a temporary `HOME` too, or state that the three demo runs are accepted there and removed by step 8.

### [PASS] The load test is gated by the existing CI run

CI runs `uv run pytest`. `testpaths` is `tests`, and `addopts` excludes only `live_docker` (`pyproject.toml:97–99`). So `tests/load/test_run_outcome_latency.py` gates CI without a wiring task, as Task 9.3 (line 208) says.

### [PASS] Task 12.3's five call sites and its item-path rule match the code

`run()` calls `_run_pipeline_sdk` at run.py:1686, 1756 and 1789, and `_run_pipeline` at 1699 and 1769: five calls on the resume, implicit and fresh paths. The `--item` and `--flagged` handlers in `run_item.py` never call `_finish_run()`, so "the item paths pass nothing" (line 257) holds.

### [PASS] The BLOCKED message reaches `checkpoint.message`, and `reason` stays `checkpoint`

The blocked-tasks event returns the blocker text as `error` with `awaits_human` (`events/builtin/blocked_tasks.py:94–96`). The executor copies that error onto the dispatch result (executor.py:1281–1283), so `failed_action()` returns it and Task 8.3's assertion (line 189) holds. `StepResult.error` is set only when the pause is `waiting` (executor.py:1358), so `reason` stays `checkpoint` (`state.py:705`).

### [PASS] The grep criteria and the `"required"` sites in Tasks 11.4 and 16 are right

Task 16.1's four modules hold every `"required"` comparison: `classification.py:711`, `executor.py:607`, `run.py:146`, `206` and `707`, and `review_revise.py:227`. Task 16.3's grep (line 324) finds nothing after the change. Task 11.4's grep (line 242) passes once Tasks 1.2 and 11.3 are done. Its remaining hits at run.py:811–851 sit in functions Task 11.3 removes, and the others are in Task 1.2's list.

### Run Digest

- Response length: 24819 chars
- Response is newline-free: no
- Tool calls made: 96
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 97
- Tokens — prompt / cached / cache write / completion / reasoning: 10647934 / 10299659 / 348167 / 210052 / not computed
- Duration: 828.9 s
- Cost: $1.24 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 14
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 14
- Finding-shaped matches — surviving validation: 14
