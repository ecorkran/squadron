---
docType: review
layer: project
reviewType: code
slice: background-runs
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: PASS
verdictSource: derived
sourceDocument: project-documents/user/slices/482-slice.background-runs.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261225
dateUpdated: 20261225
reviewedSha: 7f312eb2089690e2b740efca03b23e5b8fe5b9da
reviewedBlob: b6c076f5edc5bd75cb5d8a5c5575a149b08d251b
reviewedBlobCurrent: true
revision_number: 1
injected: []
filesRead:
  - "src/squadron/cli/background/launcher.py"
  - "src/squadron/cli/commands/run_background.py"
  - "tests/cli/background/failure_cases.py"
  - "src/squadron/cli/background/start.py"
  - "tests/cli/background/test_failures.py"
  - "tests/cli/test_run_background_resume.py"
  - "tests/cli/background/stand_in.py"
  - "tests/cli/background/resume_failure_cases.py"
  - "src/squadron/cli/background/messages.py"
  - "src/squadron/cli/background/worker.py"
  - "docs/COMMANDS.md"
  - "project-documents/user/slices/482-slice.background-runs.md"
  - "src/squadron/cli/commands/run_directory.py"
  - "tests/cli/background/support.py"
searches:
  - "grep StartResult|StartInterruptedError|_unconfirmed|START_UNCONFIRMED|NEW_RUN_CASES|start_unconfirmed|ended before it confirmed in ."
  - "grep start_unconfirmed|START_UNCONFIRMED|unconfirmed|ended before|not confirmed in /Users/manta/source/repos/manta/squadron"
  - "grep stand_in|def say|import os|signal in /Users/manta/source/repos/manta/squadron/tests/cli/background"
  - "grep line-length|line_length in /Users/manta/source/repos/manta/squadron"
  - "grep def failed|def ready|def started in /Users/manta/source/repos/manta/squadron/src/squadron/cli/background/start_hook.py"
  - "grep working_directory|def claim in /Users/manta/source/repos/manta/squadron/src/squadron/pipeline/state.py"
  - "grep chdir|Resuming .* in  in /Users/manta/source/repos/manta/squadron/src/squadron/cli"
  - "grep PAUSING|NO_MODEL|class Scratch|def run_sq|def start_sq|pipelines in /Users/manta/source/repos/manta/squadron/tests/cli/background/support.py"
  - "grep enter_run_directory|run_directory import|_enter_ in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ALIAS\\s*=|aliases|model_id\\s*= in /Users/manta/source/repos/manta/squadron/tests/cli/background/support.py"
turns: 27
promptTokens: 635629
cachedTokens: 572733
cacheWriteTokens: 62876
completionTokens: 8691
durationSeconds: 58.1
costUsd: 0.396249
runId: run-20261225-p6-85865702
squadronVersion: 0.26.2
findings:
  - id: F001
    severity: note
    category: test-debt
    summary: "The working-directory assertion can't show where the worker ran"
    location: "tests/cli/test_run_background_resume.py:147-151"
---

# Review: code — slice 482

**Verdict:** PASS
**Model:** sonnet-high-behavior
**Earlier findings:** carried 0, new 1, closed 1

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 2 findings | $0.3962 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | test-debt | CONCERN | tests/cli/test_run_background_resume.py:180-185 | The "another model" resume test passes even if `--model` is ignored |

## Earlier findings

Round diff: 457484b71ca03640e7ac505732f545a0a03c0294..5bfb920aeee86bca7e5a4f4f51574b83395e9200.

| Id | Severity | Location | Title | Result | Decided by | Note |
|---|---|---|---|---|---|---|
| F001 | CONCERN | src/squadron/cli/commands/run_background.py:264-265 | An unconfirmed start discards why it was unconfirmed and can blame the worker for the launcher's own kill | closed | judge | — |

## Findings

### [NOTE] The working-directory assertion can't show where the worker ran

The docstring of `_assert_resumed_in_its_project` says the resume happened in the run's directory, not the caller's. However, `receipt["working_directory"]` is read from the run's record by the launcher (`_resume_keys`, `src/squadron/cli/commands/run_background.py:118-132`). It equals `scratch.project` wherever the worker ran.

The `failure is None` check may catch a wrong directory indirectly, through pipeline loading. The direct evidence is the worker's log line `Resuming <run> in <project>`, which `test_an_accepted_pause_goes_on_from_another_directory` already checks. The helper could assert that line too.

Reviewer: sonnet-high

### Run Digest

- Response length: 1251 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 27
- Tokens — prompt / cached / cache write / completion / reasoning: 635629 / 572733 / 62876 / 8691 / not computed
- Duration: 58.1 s
- Cost: $0.40
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
