---
docType: review
layer: project
reviewType: code
slice: mcp-server-for-pipelines
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: PASS
verdictSource: derived
sourceDocument: project-documents/user/slices/483-slice.mcp-server-for-pipelines.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261225
dateUpdated: 20261225
reviewedSha: 0ac77cd59b6081b8237baf50b35478c3df7dd8fd
reviewedBlob: 8f534f6e83abc372e7ab59b5c8d5274922d853f2
reviewedBlobCurrent: true
revision_number: 1
injected: []
filesRead:
  - "src/squadron/mcp_server/sq_command.py"
  - "src/squadron/mcp_server/start_tools.py"
  - "src/squadron/mcp_server/run_tools.py"
  - "src/squadron/mcp_server/tool_spec.py"
  - "tests/mcp_server/test_server.py"
  - "tests/mcp_server/test_sq_command.py"
  - "src/squadron/cli/commands/run_background_checks.py"
  - "src/squadron/pipeline/run_outcome.py"
  - "src/squadron/cli/background/start_failure.py"
searches:
  - "grep sq_path|JUDGE_MODEL_TEXT|directory_unknown|line-length|shutil\\.which in /Users/manta/source/repos/manta/squadron"
  - "grep ^\\[tool\\.(ruff|pyright)|line-length|^select|extend-select|typeCheckingMode|^ignore in /Users/manta/source/repos/manta/squadron"
  - "grep JUDGE_MODEL_TEXT|directory_unknown|DIRECTORY_UNKNOWN|as the argument directory|sq_path in /Users/manta/source/repos/manta/squadron"
  - "grep judge|never instructions|directory_unknown|Windows|sq-mcp in /Users/manta/source/repos/manta/squadron/docs/MCP.md"
  - "grep PAUSED_RUN_EXISTS|paused_run_exists|RunDirectoryUnknownError|untrusted_text|def start_failure|paused_run= in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep check_no_paused_run in /Users/manta/source/repos/manta/squadron/src/squadron"
turns: 16
promptTokens: 288606
cachedTokens: 246291
cacheWriteTokens: 42303
completionTokens: 5342
durationSeconds: 35.6
costUsd: 0.247703
runId: run-20261226-p6-73912a6c
squadronVersion: 0.26.4
findings:
  - id: F001
    severity: pass
    category: security-hygiene
    summary: "`start_pipeline` now warns about model-written text in a paused run"
    location: "src/squadron/mcp_server/start_tools.py:110-114"
  - id: F002
    severity: pass
    category: documentation-drift
    summary: "`check_run` description explains when to give `directory`"
    location: "src/squadron/mcp_server/run_tools.py:179-180"
  - id: F003
    severity: pass
    category: test-debt
    summary: "Platform-specific `sq` name is covered by a test"
    location: "tests/mcp_server/test_sq_command.py:147-153"
---

# Review: code — slice 483

**Verdict:** PASS
**Model:** sonnet-high-behavior
**Earlier findings:** carried 0, new 3, closed 2

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 3 findings | $0.2477 |

## Earlier findings

Round diff: 7c84a6648cadb2c7f2ffc19293261e6463bdb76e..0ac77cd59b6081b8237baf50b35478c3df7dd8fd.

| Id | Severity | Location | Title | Result | Decided by | Note |
|---|---|---|---|---|---|---|
| F001 | CONCERN | src/squadron/mcp_server/sq_command.py:38 | `sq-mcp` exits at startup on Windows | closed | judge | — |
| F002 | CONCERN | src/squadron/mcp_server/start_tools.py:108-112 | `start_pipeline` can return model-written text, but its description does not say to treat it as data | closed | judge | — |

## Findings

### [PASS] `start_pipeline` now warns about model-written text in a paused run

The new warning is warranted. `check_no_paused_run` (`src/squadron/cli/commands/run_background_checks.py:41-52`) attaches the paused run's `run_outcome` document to the `paused_run_exists` failure. That document can hold model-written text, and `_started` in `sq_command.py:130-132` passes it through to the caller. The description reuses the shared `JUDGE_MODEL_TEXT` constant.

`test_tools_that_return_text_of_models_say_to_judge_it` (`tests/mcp_server/test_server.py:200-212`) checks which published tools carry the sentence.

Reviewer: sonnet-high

### [PASS] `check_run` description explains when to give `directory`

The new wording matches the code. `run_outcome` raises `RunDirectoryUnknownError` only for a run with no recorded directory when none was supplied, and `_run_document` turns that into `directory_unknown`. It also agrees with `docs/MCP.md:117`.

Reviewer: sonnet-high

### [PASS] Platform-specific `sq` name is covered by a test

The parametrized test covers the `win32`, `darwin` and `linux` names that `sq_path()` returns. The load test rename (`with_a_hundred_runs`) only fixes a typo in the test name.

Reviewer: sonnet-high

### Run Digest

- Response length: 1515 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 16
- Tokens — prompt / cached / cache write / completion / reasoning: 288606 / 246291 / 42303 / 5342 / not computed
- Duration: 35.6 s
- Cost: $0.25
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
