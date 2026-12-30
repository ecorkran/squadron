---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: squadron
  number: 453
  url: https://github.com/ecorkran/squadron/pull/453
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: PASS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/453
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261227
dateUpdated: 20261227
reviewedSha: 0a7f0ba39af84c023d25ee938bdc2175f88bb8d0
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-453-ff6ed441/src/squadron/pipeline/pause_hook.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-453-ff6ed441/src/squadron/pipeline/state.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-453-ff6ed441/src/squadron/cli/commands/run.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-453-ff6ed441/src/squadron/config/manager.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-453-ff6ed441/docs/PIPELINES.md"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-453-ff6ed441/src/squadron/mcp_server/instructions.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-453-ff6ed441/commands/sq/monitor.md"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-453-ff6ed441/src/squadron/pipeline/pause_kind.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-453-ff6ed441/tests/cli/test_run_pause_hook.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-453-ff6ed441/docs/COMMANDS.md"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-453-ff6ed441/docs/AGENT-OVERVIEW.md"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-453-ff6ed441/CHANGELOG.md"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-453-ff6ed441/tests/mcp_server/test_instructions.py"
searches:
  - "grep has_pause_command|command_takes_pause|pause_command_configured|_has_pause_command|_saved_as_paused|checkpoint_kind|on_pause_kinds|on_pause_command in ."
  - "grep def get_config|def _read_toml|def resolve_config|def set_config in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-453-ff6ed441/src/squadron/config/manager.py"
  - "grep has_pause_command|command_takes_pause|pause_command_configured|_has_pause_command|_saved_as_paused|on_pause_kinds|on_pause_command in ."
  - "grep def checkpoint_kind in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-453-ff6ed441/src/squadron/pipeline/pause_kind.py"
  - "grep set_config\\(|class ConfigKey|choices|validator in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-453-ff6ed441/src/squadron"
  - "grep _finish_run\\(|_run_pipeline\\(|pause_hook|record_step_completed|\\.observer\\( in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-453-ff6ed441/src/squadron"
  - "grep pause_kind|^from|^import|^    from in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-453-ff6ed441/src/squadron/pipeline/state.py"
  - "grep pause_command|on_pause in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-453-ff6ed441/tests"
  - "grep import .*pause_hook|from squadron\\.pipeline\\.(state|pause_kind|executor) import|from squadron\\.pipeline import in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-453-ff6ed441/src/squadron/cli"
  - "grep has_pause_command|on_pause in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-453-ff6ed441/project-documents/user"
  - "grep pause command|pause_command in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-453-ff6ed441/commands"
  - "grep set_config\\( in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-453-ff6ed441/src"
turns: 26
promptTokens: 500506
cachedTokens: 433854
cacheWriteTokens: 66636
completionTokens: 12052
durationSeconds: 78.1
costUsd: 0.431871
squadronVersion: 0.26.9
findings:
  - id: F001
    severity: note
    category: correctness
    summary: "An empty command string still claims pauses"
    location: "src/squadron/pipeline/pause_hook.py:53-55"
  - id: F002
    severity: note
    category: error-handling-observability
    summary: "The warning names the wrong key when the kinds value is bad"
    location: "src/squadron/pipeline/pause_hook.py:60"
  - id: F003
    severity: pass
    category: correctness
    summary: "The flag is computed from the saved pause and written with it"
    location: "src/squadron/pipeline/state.py:755-778"
  - id: F004
    severity: pass
    category: test-debt
    summary: "Tests cover the new rule"
    location: "tests/pipeline/test_pause_hook.py:127-163"
---

# Review: code — PR #453

**Verdict:** PASS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 5 findings | $0.4319 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | documentation-drift | CONCERN | CHANGELOG.md:22 | Release note omits what an existing answering command must now do |

## Findings

### [NOTE] An empty command string still claims pauses

`_configured` treats only `None` as "no command". With `pipeline.on_pause_command = ""`, for example to switch off a user-level command in one project, `command_takes_pause` returns true for a listed kind.

`start_pause_command` then tries to execute the run id as a program and only logs a warning. The monitor and agents stand back from a pause nothing will answer, until the monitor's wait times out.

The old `is not None` check did the same, so this PR didn't introduce it. Returning `None` for a blank string would fix it.

Reviewer: sonnet-high

### [NOTE] The warning names the wrong key when the kinds value is bad

A typo in `pipeline.on_pause_kinds` logs "cannot read pipeline.on_pause_command, so no command starts: pipeline.on_pause_kinds: unknown kind …". The cause is still in the text, but the opening points at a key that was read without trouble. Wording such as "cannot read the on-pause settings" would cover both cases.

Reviewer: sonnet-high

### [PASS] The flag is computed from the saved pause and written with it

The paused step is appended and the checkpoint set before `has_pause_command(state)` is called. That gives `checkpoint_kind` what it needs, including the parent-conflict and not-converging fields. `_save` runs afterwards, so no write shows the pause with a provisional flag.

A bad kinds value, a malformed file or an unreadable file is caught in `_configured`, so the pause is still saved. Item resumes pass no callback and record `false`, which matches `docs/COMMANDS.md:1065`.

Reviewer: sonnet-high

### [PASS] Tests cover the new rule

The tests cover every `CheckpointKind`, both listed and unlisted, plus the default list, lenient parsing, unknown kinds and non-string values. `tests/cli/test_run_pause_hook.py:245` checks that the command starts for a pause that isn't its own. `tests/config/test_cli_config.py:37` checks that a refused value leaves the earlier one in place.

Reviewer: sonnet-high

### Run Digest

- Response length: 2513 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 26
- Tokens — prompt / cached / cache write / completion / reasoning: 500506 / 433854 / 66636 / 12052 / not computed
- Duration: 78.1 s
- Cost: $0.43
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
