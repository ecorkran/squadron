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
reviewedSha: 91a5adaa0efa649e6543f71813b74acf57302125
reviewedBlob: c8aca3078d529d9e72569bbcbf6ba5c553a7c24c
reviewedBlobCurrent: true
revision_number: 1
injected: []
filesRead:
  - "src/squadron/cli/run_recovery.py"
  - "src/squadron/pipeline/run_outcome.py"
  - "src/squadron/review/git_utils.py"
  - "src/squadron/pipeline/run_resume.py"
  - "src/squadron/pipeline/loader.py"
  - "src/squadron/pipeline/resume_options.py"
  - "tests/pipeline/test_loader.py"
searches:
  - "grep checkout_root|_show_toplevel|_toplevel\\(|_NO_REPOSITORY|def run_git|^import|^from|_logger in /Users/manta/source/repos/manta/squadron/src/squadron/review/git_utils.py"
  - "grep checkout_root|warn_of_problem|_warn_of\\b|discover_pipelines in /Users/manta/source/repos/manta/squadron"
  - "grep print_recovery in /Users/manta/source/repos/manta/squadron"
  - "grep def warned|def completed_batch_run|def write_batch_pipeline in /Users/manta/source/repos/manta/squadron/tests/pipeline/run_listing_support.py"
  - "grep def _printed|def sm\\b|chdir|def project in /Users/manta/source/repos/manta/squadron/tests/cli/test_run_recovery.py"
  - "grep LC_ALL|LANGUAGE|LC_MESSAGES|GIT_DIR\\b|not a git repository in /Users/manta/source/repos/manta/squadron/src"
  - "grep run_git|_show_toplevel|setenv\\(\"LC|subprocess\\.run in /Users/manta/source/repos/manta/squadron/tests/review/test_git_utils.py"
  - "grep def temp_git_repo in /Users/manta/source/repos/manta/squadron/tests"
  - "grep checkout_root|git refus|dubious|another user|UTF-8|utf-8 in /Users/manta/source/repos/manta/squadron/docs/COMMANDS.md"
  - "grep _show_toplevel|find_git_root\\( in /Users/manta/source/repos/manta/squadron/src"
  - "grep Skipping invalid pipeline in /Users/manta/source/repos/manta/squadron/tests"
turns: 20
promptTokens: 226123
cachedTokens: 184342
cacheWriteTokens: 41771
completionTokens: 7298
durationSeconds: 45.7
costUsd: 0.259067
runId: run-20261225-p6-090395b5
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "`sq pipelines list --json` crashes on a pipeline file that is not UTF-8"
    location: "src/squadron/cli/commands/pipelines.py:63"
  - id: F002
    severity: note
    category: error-handling-observability
    summary: "A broken `.git` pointer is still treated as \"outside a repository\" without a warning"
    location: "src/squadron/review/git_utils.py:419"
  - id: F003
    severity: pass
    category: correctness
    summary: "A completed batch with an undeterminable resume point now logs its reason"
    location: "src/squadron/cli/run_recovery.py:56-58"
---

# Review: code — slice 481

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior
**Earlier findings:** carried 1, new 2, closed 2

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 3 findings | $0.2591 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | test-debt | CONCERN | tests/pipeline/test_loader.py:181-193 | No test asserts the warning when a pipeline file is skipped |

## Earlier findings

Round diff: 790bf8b539892aa6528d1501f9b8402a51a17962..e3ee95d757dad97a0da7687bdaaee06182540200.

| Id | Severity | Location | Title | Result | Decided by | Note |
|---|---|---|---|---|---|---|
| F001 | CONCERN | src/squadron/cli/run_recovery.py:53-54 | A completed batch with open items can end with no retry command and no message | closed | judge | — |
| F002 | CONCERN | src/squadron/cli/commands/pipelines.py:63 | `sq pipelines list --json` crashes on a pipeline file that is not UTF-8 | open | judge | claimed addressed over untouched src/squadron/cli/commands/pipelines.py:63 |
| F003 | CONCERN | src/squadron/review/git_utils.py:417 | `checkout_root` treats any git refusal as "not in a repository" | closed | judge | — |

## Findings

### [CONCERN] `sq pipelines list --json` crashes on a pipeline file that is not UTF-8
carried-from: 0

`discover_pipelines` catches only `(OSError, yaml.YAMLError, PydanticValidationError)` (`loader.py:313`). `UnicodeDecodeError` is a `ValueError`, so one such file in the `--cwd` project raises a traceback and no list is printed. An outside caller gets no JSON at all.

- **Untested path:** `show --json` handles this, and its test includes `b"\xff"`. `list` has no broken-file test.
- **Wrong comment:** `run_resume.py:53-55` says `_DEFINITION_ERRORS` is "the set discover_pipelines narrows to". It now includes `UnicodeDecodeError`, which `discover_pipelines` does not catch.

Add `UnicodeDecodeError` to the `except` in `discover_pipelines`, and add a `list --json` test with a bad file.

A related point: when a broken project file hides a built-in, `list --json` skips it and reports the built-in as the source. `show --json` exits 1 for the same name.

Reviewer: sonnet-high

### [NOTE] A broken `.git` pointer is still treated as "outside a repository" without a warning

The check looks for the substring `not a git repository`. As I recall git's messages (I did not run this), a `.git` file pointing at a missing directory also fails with `fatal: not a git repository: <gitdir>`. That happens to a linked worktree whose main repository was moved or deleted.

In that case `checkout_root` uses the directory itself and logs nothing. Matching the longer `not a git repository (or any` would limit the quiet path to real "no repository" answers.

Reviewer: sonnet-high

### [PASS] A completed batch with an undeterminable resume point now logs its reason

I checked the problems `resolve_resume` can return for a completed run:
- `warn_of_problem` covers `PIPELINE_UNAVAILABLE`, `PIPELINE_CHANGED` and `DIRECTORY_GONE`.
- `resolve_resume` already logs `REPORT_UNREADABLE` and `ITEM_RESUME_UNSUPPORTED`.

The `failures[state.load_target]` lookup is populated whenever `PIPELINE_UNAVAILABLE` is returned. The new test covers the missing-pipeline case and asserts the warning.

Reviewer: sonnet-high

### Run Digest

- Response length: 1638 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 20
- Tokens — prompt / cached / cache write / completion / reasoning: 226123 / 184342 / 41771 / 7298 / not computed
- Duration: 45.7 s
- Cost: $0.26
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
