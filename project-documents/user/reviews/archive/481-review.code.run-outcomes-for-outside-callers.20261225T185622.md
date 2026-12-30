---
docType: review
layer: project
reviewType: code
slice: run-outcomes-for-outside-callers
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261225
dateUpdated: 20261225
reviewedSha: 790bf8b539892aa6528d1501f9b8402a51a17962
reviewedBlob: c8aca3078d529d9e72569bbcbf6ba5c553a7c24c
reviewedBlobCurrent: true
injected: []
filesRead:
  - "src/squadron/cli/run_recovery.py"
  - "src/squadron/pipeline/run_resume.py"
  - "src/squadron/pipeline/resume_options.py"
  - "src/squadron/pipeline/run_document.py"
  - "src/squadron/pipeline/run_outcome.py"
  - "src/squadron/pipeline/run_listing.py"
  - "src/squadron/cli/commands/runs.py"
  - "src/squadron/cli/commands/run.py"
  - "src/squadron/pipeline/loader.py"
  - "src/squadron/pipeline/pause_kind.py"
  - "src/squadron/pipeline/state.py"
  - "src/squadron/pipeline/run_prune.py"
  - "docs/COMMANDS.md"
  - "project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md"
searches:
  - "grep _finish_run|_run_pipeline_sdk\\(|_run_pipeline\\(|pause_hook|start_pause_command|_display_result|_held_pause|print_recovery|LazySessionConnectError|run_id = |resume_command in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep _load_yaml|_display_recovery|_held_pause_text|_parent_conflict_text|_not_converging_text|_agent_question|run_producer_only import|from squadron\\.pipeline\\.run_outcome|from squadron\\.pipeline\\.run_listing|run_outcome\\(|DefinitionCache|load_definition|sq run --resume|!= \"required\"|== \"required\" in /Users/manta/source/repos/manta/squadron"
  - "grep RESUMABLE_STATUSES|def first_unfinished_step_of|def paused_on_parent_conflict|def paused_not_converging|def load_target|def not_converging_pause|def init_run|def list_runs in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep def _resume_params|def _resolve_resume_iteration|def enter_run_directory|def _refuse_live_run in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep step_completed\\(|status=ExecutionStatus\\.PAUSED|return _finalize|return PipelineResult|ExecutionStatus\\.PAUSED in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/executor.py"
  - "grep sq run --resume in /Users/manta/source/repos/manta/squadron/src"
  - "list_files project-documents/user/**/481* in ."
  - "grep sq runs|sq pipelines|resume_options|has_pause_command|--project|--cwd|untrusted_text|unfinished_pause in /Users/manta/source/repos/manta/squadron/docs/COMMANDS.md"
  - "grep def run_git\\( in /Users/manta/source/repos/manta/squadron/src/squadron/review/git_utils.py"
  - "grep D3|D6|D8|unreadable|cannot tell in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md"
  - "grep _display_result|print_stop_line|print_recovery|_exit_code|rprint\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/run_item.py"
  - "grep def print_lines in /Users/manta/source/repos/manta/squadron/src/squadron/cli/run_views.py"
  - "grep def check_item_flags|def check_resume|decision is not None|instructions is not None|def handle_flagged_resume in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands"
  - "grep UnicodeDecodeError|def discover_pipelines in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/loader.py"
  - "grep ### D9 in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/481-slice.run-outcomes-for-outside-callers.md"
  - "grep resume|pipeline unavailable|end of a run|--flagged in /Users/manta/source/repos/manta/squadron/commands/agents/sq-monitor/SKILL.md"
  - "grep Resume with:|Answer with:|Retry flagged items:|Accept the document as is:|Run one more round anyway: in /Users/manta/source/repos/manta/squadron"
  - "grep discover_pipelines\\(project_dir|def checkout_root|def _toplevel|return Path\\(_toplevel|if result\\.returncode != 0 in /Users/manta/source/repos/manta/squadron/src/squadron"
turns: 33
promptTokens: 2103780
cachedTokens: 1865527
cacheWriteTokens: 238233
completionTokens: 19823
durationSeconds: 125.1
costUsd: 1.39613
runId: run-20261225-p6-090395b5
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: error-handling-observability
    summary: "A completed batch with open items can end with no retry command and no message"
    location: "src/squadron/cli/run_recovery.py:53-54"
  - id: F002
    severity: concern
    category: correctness
    summary: "`sq pipelines list --json` crashes on a pipeline file that is not UTF-8"
    location: "src/squadron/cli/commands/pipelines.py:63"
  - id: F003
    severity: concern
    category: error-handling-observability
    summary: "`checkout_root` treats any git refusal as \"not in a repository\""
    location: "src/squadron/review/git_utils.py:417"
  - id: F004
    severity: pass
    category: architectural-decay
    summary: "Resume options and pause classification come from one place"
    location: "src/squadron/pipeline/resume_options.py:82-146"
---

# Review: code — slice 481

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 4 findings | $1.3961 |

## Findings

### [CONCERN] A completed batch with open items can end with no retry command and no message

`print_recovery` reports unknown options only when `state.status in RESUMABLE_STATUSES`, which covers paused and failed runs. A completed batch is resolved through `_resolve_items` (`run_resume.py:227-257`) and can return a `ResumeProblem`. In that case `options` is `None`, and neither a command nor an error is printed.

- **Silent cases:** for `PIPELINE_UNAVAILABLE`, the only log is at DEBUG (`run_resume.py:163`). `PIPELINE_CHANGED` and `DIRECTORY_GONE` log nothing.
- **Partly visible cases:** `REPORT_UNREADABLE` and `ITEM_RESUME_UNSUPPORTED` log a warning from `resolve_resume`.
- **Regression:** the removed `_display_recovery` built "Retry flagged items" from the in-memory report, so it did not depend on reloading the pipeline. A pipeline file that is broken or edited during a long batch now makes the hint disappear.

Design D3 names only paused and failed runs, but a silent failure path goes against the failure-mode rule. Print the error whenever `problem is not None`, and leave out `ITEM_RESUME_UNSUPPORTED` if its silence is intended. No test covers a completed batch whose pipeline cannot be loaded.

Reviewer: sonnet-high

### [CONCERN] `sq pipelines list --json` crashes on a pipeline file that is not UTF-8

`discover_pipelines` catches only `(OSError, yaml.YAMLError, PydanticValidationError)` (`loader.py:313`). `UnicodeDecodeError` is a `ValueError`, so one such file in the `--cwd` project raises a traceback and no list is printed. An outside caller gets no JSON at all.

- **Untested path:** `show --json` handles this, and its test includes `b"\xff"`. `list` has no broken-file test.
- **Wrong comment:** `run_resume.py:53-55` says `_DEFINITION_ERRORS` is "the set discover_pipelines narrows to". It now includes `UnicodeDecodeError`, which `discover_pipelines` does not catch.

Add `UnicodeDecodeError` to the `except` in `discover_pipelines`, and add a `list --json` test with a bad file.

A related point: when a broken project file hides a built-in, `list --json` skips it and reports the built-in as the source. `show --json` exits 1 for the same name.

Reviewer: sonnet-high

### [CONCERN] `checkout_root` treats any git refusal as "not in a repository"

`_toplevel` returns `None` for every non-zero exit, and `checkout_root` then falls back to the directory itself. Git also exits non-zero inside a real repository, for example on "detected dubious ownership" (`safe.directory`) or a corrupt repository.

- **Listing:** if a server runs as a different user, `sq runs list --project <subdirectory>` matches nothing and gives no explanation.
- **Recording:** a run started in a subdirectory under that condition saves the subdirectory as `project_root` for good.

This is a silent fallback, and design D7 reserves it for directories outside a repository. Fall back only when git says it is not a repository. For other refusals, return `None` and log git's stderr. No test covers this case.

Reviewer: sonnet-high

### [PASS] Resume options and pause classification come from one place

The terminal output, `runs wait --json` and `runs list --json` all go through `resolve_resume` and `resume_options`. The `accept` restriction to loop steps matches the refusal in `_resume_params`. Tests check that the terminal and JSON agree for every `CheckpointKind`.

Reviewer: sonnet-high

### Run Digest

- Response length: 3698 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 33
- Tokens — prompt / cached / cache write / completion / reasoning: 2103780 / 1865527 / 238233 / 19823 / not computed
- Duration: 125.1 s
- Cost: $1.40
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
