---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: squadron
  number: 461
  url: https://github.com/ecorkran/squadron/pull/461
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/461
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261229
dateUpdated: 20261229
reviewedSha: cf859e67337e424bf310a52945879abe8a56e081
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-461-f0fd4271/src/squadron/tools/cf_tools.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-461-f0fd4271/tests/tools/test_cf_tools.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-461-f0fd4271/src/squadron/tools/mcp_bridge.py"
searches:
  - "grep cf_build_context|CF_BUILD_CONTEXT_NAME|context_build|CF_MCP_CONTEXT_BUILD|CfToolSpec\\( in ."
  - "grep line-length|extend-select|^select in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-461-f0fd4271/pyproject.toml"
  - "grep instruction|context_build|CF_BUILD|cf_tools in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-461-f0fd4271/tests/tools/test_cf_contract_live.py"
  - "list_files **/context-forge*/**/*{context,Context}*.{js,ts} in /opt/homebrew/lib/node_modules"
  - "grep json\\.loads\\(.*arguments|executors?\\[[^\\]]*\\]\\(|await executor\\( in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-461-f0fd4271/src/squadron"
turns: 9
promptTokens: 133942
cachedTokens: 96671
cacheWriteTokens: 37263
completionTokens: 3708
durationSeconds: 26.0
costUsd: 0.19619
squadronVersion: 0.26.13
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "A blank or null `instruction` bypasses the phase default"
    location: "src/squadron/tools/cf_tools.py:191-195"
  - id: F002
    severity: note
    category: test-debt
    summary: "The tests do not show that the phase name selects a prompt"
    location: "tests/tools/test_cf_tools.py:124-133"
  - id: F003
    severity: pass
    category: correctness
    summary: "The phase-only override is fixed and tested"
    location: "src/squadron/tools/cf_tools.py:134-136"
---

# Review: code — PR #461

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 3 findings | $0.1962 |

## Findings

### [CONCERN] A blank or null `instruction` bypasses the phase default

`_map_arguments` only checks whether the key is present (`param not in supplied`), not whether it holds a value:

- **Blank or null `instruction`:** for `{"phase": "Phase 5: Task Breakdown", "instruction": ""}` or `"instruction": null`, no default is applied and the empty value is forwarded. The likely results are that Context Forge falls back to the stored instruction (the bug this PR fixes) or rejects the call. I have not confirmed which.
- **Blank `phase`:** `{"phase": ""}` is now copied into `instruction` as well, so one blank override becomes two.

Nothing upstream removes these values. `src/squadron/providers/openai/agent.py:472` parses the model's JSON and `agent.py:508` passes it straight to the executor. Models often fill optional parameters with `""` or `null`, and these are the models this tool serves. The docstring at `cf_tools.py:187-188` also says an unspecified override never reads as an explicit blank.

Treat blank and null values as not supplied before applying defaults. Required parameters are already checked by `_missing_required`, so this only affects optional ones:

```python
supplied = {
    key: value
    for key, value in args.items()
    if value is not None and not (isinstance(value, str) and not value.strip())
}
```

Add `test_argument_mapping` cases for a phase with a blank `instruction` and with a null one.

Reviewer: sonnet-high

### [NOTE] The tests do not show that the phase name selects a prompt

The new case checks what squadron sends. The live contract test builds its expectations from tool names and argument names (`tests/tools/test_cf_contract_live.py:70`), so passing it does not show that Context Forge resolves `"Phase 5: Task Breakdown"` as an instruction to that phase's prompt. The same applies to the PR's statement that this matches `cf build --phase`.

A short form such as `"Phase 5"` is now sent as the instruction too. The parameter description asks for the full name, but nothing enforces it. If Context Forge is available, one live build with a phase override would confirm both behaviours.

Reviewer: sonnet-high

### [PASS] The phase-only override is fixed and tested

- An explicit `instruction` still takes precedence over the default.
- A slice-only or empty call sends no `instruction`, as before.
- `args` is copied, so the caller's dictionary is not changed.
- The new test case covers the phase-only path.
- The descriptions no longer call `instruction` free text.
- `CHANGELOG.md:19` records the fix.

Reviewer: sonnet-high

### Run Digest

- Response length: 2871 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 9
- Tokens — prompt / cached / cache write / completion / reasoning: 133942 / 96671 / 37263 / 3708 / not computed
- Duration: 26.0 s
- Cost: $0.20
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
