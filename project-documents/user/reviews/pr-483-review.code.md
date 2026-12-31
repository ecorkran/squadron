---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: squadron
  number: 483
  url: https://github.com/ecorkran/squadron/pull/483
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/483
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261231
dateUpdated: 20261231
reviewedSha: c4e330c81813cde36927d03a30c14e02e78cca05
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-483-67e9c46a/src/squadron/cli/commands/run.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-483-67e9c46a/src/squadron/cli/commands/run_directory.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-483-67e9c46a/src/squadron/pipeline/state.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-483-67e9c46a/src/squadron/pipeline/run_project.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-483-67e9c46a/src/squadron/cli/commands/run_background_checks.py"
searches:
  - "grep find_matching_run|def checkout_root|def enter_run_directory|def check_no_paused_run|project_root in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-483-67e9c46a/src"
  - "grep def checkout_root in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-483-67e9c46a/src/squadron/review/git_utils.py"
  - "grep enter_run_directory|def _set_run_options|def _run_record_identity|def _normalize_pipeline_arg|def _resume_question|def _held_pause|def _load_run_definition|def _check_cf|_check_cf\\(|def _locked|io_dir|load_target in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-483-67e9c46a/src/squadron"
  - "grep def recorded_directory in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-483-67e9c46a/src/squadron/pipeline/recorded_directory.py"
  - "grep def load_pipeline in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-483-67e9c46a/src/squadron/pipeline"
  - "grep def shell_dir|def state_mgr|def run_test_git in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-483-67e9c46a/tests"
  - "grep def first_unfinished_step in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-483-67e9c46a/src/squadron/pipeline/state.py"
  - "grep def resolve_pipeline|def _project_pipeline|_PROJECT_DIR|project-documents/user/pipelines|Path\\.cwd\\(\\)|def _default_project_dir in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-483-67e9c46a/src/squadron/pipeline/loader.py"
  - "grep os\\.getcwd\\(\\)|Path\\.cwd\\(\\) in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-483-67e9c46a/src/squadron/cli/commands/run.py"
  - "grep def _resume_question|def _held_pause in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-483-67e9c46a/src/squadron/cli/commands/run.py"
  - "grep _run_pipeline_sdk|find_matching_run\\.return_value|enter_run_directory in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-483-67e9c46a/tests/cli"
  - "grep paused run|offer.*resume|implicit resume|#474 in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-483-67e9c46a"
  - "grep load_pipeline\\(|narrow_for_run in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-483-67e9c46a/src/squadron/cli/commands/run.py"
turns: 23
promptTokens: 370051
cachedTokens: 306782
cacheWriteTokens: 63253
completionTokens: 9235
durationSeconds: 60.7
costUsd: 0.376553
squadronVersion: 0.26.16
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "Pipeline definition is loaded before the move to the run's directory"
    location: "src/squadron/cli/commands/run.py:1837"
  - id: F002
    severity: note
    category: correctness
    summary: "The directory also changes when nothing will be resumed"
    location: "src/squadron/cli/commands/run.py:1837"
  - id: F003
    severity: note
    category: other
    summary: "Runs with no recorded directory still resume in the current checkout"
    location: "src/squadron/cli/commands/run_directory.py:33-34"
  - id: F004
    severity: pass
    category: correctness
    summary: "The search is limited to this checkout, with tests"
    location: "src/squadron/cli/commands/run.py:1826-1828"
---

# Review: code — PR #483

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 4 findings | $0.3766 |

## Findings

### [CONCERN] Pipeline definition is loaded before the move to the run's directory

`definition` is loaded at `run.py:1800`, from the shell's directory. The new `enter_run_directory` call at `run.py:1837` then changes directory, and `_run_pipeline` (`run.py:465`) or `_run_pipeline_sdk` (`run.py:616`) loads the pipeline again from the new one.

Project pipelines are found relative to `Path.cwd()`, not the checkout root (`pipeline/loader.py:54-55`). The offer covers every run of the checkout, so the shell and the run can be in different subdirectories. For example, a run starts at the repo root with a project override of `p5`, and you answer yes from `repo/src`:

- `implicit_from` (`run.py:1830`) and the resume iteration come from the built-in `p5`.
- `_locked` (`run.py:1848`, `run.py:1862`) decides whether to take the run lock from the built-in too.
- The steps that run come from the override.

This can resume at the wrong step, fail on a step name that doesn't exist, or skip the lock for a pipeline that changes files.

`--resume` avoids this because it moves first (`run.py:1591`) and then calls `_load_run_definition` (`run.py:1742`). To match it, call `_load_run_definition(match, file=sys.stderr)` after `enter_run_directory`, and take `implicit_from` from that definition. The `_held_pause` check needs a step name before the prompt, so it has to be ordered with that in mind. Add a test where the run's directory and the shell's directory resolve the pipeline name differently.

Reviewer: sonnet-high

### [NOTE] The directory also changes when nothing will be resumed

If `implicit_from` is `None`, answering yes skips the resume block and falls through to the fresh run at `run.py:1880`. That fresh run now starts in the old run's directory, using params and a definition built in the shell's directory. If the old directory has been deleted, the command exits 1 instead of starting.

I expect this is rare, since a paused run normally has an unfinished step unless the pipeline was edited afterwards. Moving the call inside `if implicit_from is not None:` avoids it.

Reviewer: sonnet-high

### [NOTE] Runs with no recorded directory still resume in the current checkout

A run with neither `project_root` nor `working_directory` is still offered in any checkout. `enter_run_directory` returns early for it, so its steps run on the current checkout's files.

This only affects runs recorded before #303, and `--resume` behaves the same way. The PR description says an unplaced run now exits with an error, which is true for a deleted directory but not for these.

Reviewer: sonnet-high

### [PASS] The search is limited to this checkout, with tests

The call passes `project_root=checkout_root(Path.cwd())`, the same filter `check_no_paused_run` uses (`run_background_checks.py:36`). The three new tests in `tests/cli/test_run_directory.py` cover another checkout, this checkout from a subdirectory, and a deleted directory. They use a real `StateManager` and check which run is started and where.

Reviewer: sonnet-high

### Run Digest

- Response length: 3333 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 23
- Tokens — prompt / cached / cache write / completion / reasoning: 370051 / 306782 / 63253 / 9235 / not computed
- Duration: 60.7 s
- Cost: $0.38
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
