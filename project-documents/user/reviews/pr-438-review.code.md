---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: squadron
  number: 438
  url: https://github.com/ecorkran/squadron/pull/438
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: PASS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/438
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261226
dateUpdated: 20261226
reviewedSha: 86525c69c7d0c05158c3f27e6af2e24b23e9dc43
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-438-0a1d4215/tests/conftest.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-438-0a1d4215/tests/_hermetic.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-438-0a1d4215/tests/test_hermetic.py"
searches:
  - "grep XDG_|CONTEXT_FORGE|host_cf|APPDATA|expanduser|platformdirs in ."
  - "grep scope\\s*=\\s*\"(session|module|package|class)\"|os\\.environ\\.copy|dict\\(os\\.environ\\)|\\*\\*os\\.environ in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-438-0a1d4215/tests"
  - "list_files **/node_modules/@context-forge/*/dist/**/*{path,storage,config}*.js in /opt/homebrew/lib"
turns: 7
promptTokens: 87701
cachedTokens: 72215
cacheWriteTokens: 15480
completionTokens: 3113
durationSeconds: 21.6
costUsd: 0.10058
squadronVersion: 0.26.5
findings:
  - id: F001
    severity: pass
    category: correctness
    summary: "Settings variables are removed together with the `HOME` swap"
    location: "tests/conftest.py:49-50"
  - id: F002
    severity: note
    category: test-debt
    summary: "The new test proves nothing on a host that sets none of these variables"
    location: "tests/test_hermetic.py:46-47"
---

# Review: code — PR #438

**Verdict:** PASS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 2 findings | $0.1006 |

## Findings

### [PASS] Settings variables are removed together with the `HOME` swap

The list of variables is defined once, in `HOME_BYPASS_ENV_VARS` (`tests/_hermetic.py:34-40`), and both the fixture and the new test use it. `delenv(..., raising=False)` handles hosts where a variable is unset. `monkeypatch` restores the host values after each test. `host_cf` tests keep the host's registry, as intended, and the comment at `tests/_hermetic.py:31-33` explains why.

Reviewer: sonnet-high

### [NOTE] The new test proves nothing on a host that sets none of these variables

`test_nothing_leads_past_the_fresh_home` only checks that the variables are absent. On a machine that never sets them, it passes even if the `delenv` loop in `tests/conftest.py:49-50` is deleted. It would still catch that regression on GitHub runners for `XDG_CONFIG_HOME`, which they set. The existing `test_host_state_vars_are_scrubbed` has the same limitation.

The `host_cf` half of the behavior, keeping the variables, is not asserted either.

To check both on every machine, you could move the removal into a small helper in `_hermetic.py`. A test would then set the variables with `monkeypatch.setenv`, call the helper and assert they are gone. This is optional and does not block the CI fix.

Reviewer: sonnet-high

### Run Digest

- Response length: 1570 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 7
- Tokens — prompt / cached / cache write / completion / reasoning: 87701 / 72215 / 15480 / 3113 / not computed
- Duration: 21.6 s
- Cost: $0.10
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
