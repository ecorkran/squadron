---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: squadron
  number: 434
  url: https://github.com/ecorkran/squadron/pull/434
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: PASS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/squadron/pull/434
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261226
dateUpdated: 20261226
reviewedSha: 2239696174c3683b43a1dc2895726f6c16da44fb
injected: []
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-434-f4af85bd/src/squadron/pipeline/actions/compact.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-434-f4af85bd/src/squadron/pipeline/resolver.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-434-f4af85bd/src/squadron/providers/profiles.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-434-f4af85bd/src/squadron/pipeline/actions/summary.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-434-f4af85bd/src/squadron/pipeline/sdk_session.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-434-f4af85bd/src/squadron/pipeline/classification.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-434-f4af85bd/src/squadron/pipeline/executor.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-434-f4af85bd/src/squadron/pipeline/usage_capture.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-434-f4af85bd/docs/PIPELINES.md"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-434-f4af85bd/src/squadron/data/pipelines/P456.yaml"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-434-f4af85bd/tests/pipeline/actions/test_compact.py"
searches:
  - "grep resolve_full|is_sdk_profile|class ResolvedModel|def model_effort|model_effort\\( in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-434-f4af85bd/src"
  - "grep def record_from_telemetry|def note_session_mismatch|def _record|resolved\\.|alias= in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-434-f4af85bd/src/squadron/pipeline/usage_capture.py"
  - "grep compact in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-434-f4af85bd/src/squadron"
  - "grep def resolve_model_alias|def require_known_model|def model_effort in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-434-f4af85bd/src/squadron/models/aliases.py"
  - "grep compact in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-434-f4af85bd"
  - "grep current_model|def set_model in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-434-f4af85bd/src/squadron/pipeline/sdk_session.py"
  - "grep action\\.execute\\(|except Exception|merged_params|\\[\"model\"\\]|def action_model_label in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-434-f4af85bd/src/squadron/pipeline/executor.py"
  - "grep summary_model=|\\.set_model\\(|\\.compact\\(|model_override=|ClaudeAgentOptions\\( in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-434-f4af85bd/src/squadron"
  - "grep UnknownModelAliasError|ModelPoolNotImplemented|except Exception as exc: in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-434-f4af85bd/src/squadron/pipeline/executor.py"
  - "grep await action\\.execute|\\.execute\\(action_context|\\.execute\\(ctx|\\.execute\\(context in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-434-f4af85bd/src/squadron/pipeline/executor.py"
  - "grep compact in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-434-f4af85bd/src/squadron/data/pipelines/example.yaml"
  - "grep \\.execute\\( in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-434-f4af85bd/src/squadron/pipeline/executor.py"
  - "grep compact in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-434-f4af85bd/tests/pipeline/actions/test_compact.py"
  - "grep model_copy|\"model\": \"|model = \".*/|\\[aliases\\.minimax31-flash\\]|\\[aliases\\.haiku\\]|\\[aliases\\.opus-high\\] in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-434-f4af85bd/src/squadron/data/models.toml"
  - "grep \\.execute\\( in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-434-f4af85bd/src/squadron/pipeline"
  - "grep get_action_fn\\(|_run_action|execute_action in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-434-f4af85bd/src/squadron/pipeline/executor.py"
  - "grep profile_source=|def has_profile_param|alias_profile = |params\\.get\\(\"profile\"\\)|PROFILE_PARAM\\) in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-434-f4af85bd/src/squadron/pipeline"
  - "grep aliases\\.minimax31-flash\\] in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-434-f4af85bd/src"
  - "grep _SESSION_MODEL_ACTION_TYPES|_MODEL_DISPATCHING_ACTION_TYPES|_classify_alias\\( in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-squadron-434-f4af85bd/src/squadron/pipeline/classification.py"
turns: 35
promptTokens: 644033
cachedTokens: 551096
cacheWriteTokens: 92917
completionTokens: 13993
durationSeconds: 89.8
costUsd: 0.567287
squadronVersion: 0.26.4
findings:
  - id: F001
    severity: pass
    category: correctness
    summary: "Alias resolution in the compact step"
    location: "src/squadron/pipeline/actions/compact.py:80-97"
  - id: F002
    severity: note
    category: consistency-rot
    summary: "Other code still treats the compact model as the model that runs"
    location: "src/squadron/pipeline/actions/compact.py:155-164"
  - id: F003
    severity: note
    category: other
    summary: "Fallback usage records name no model"
    location: "src/squadron/pipeline/actions/compact.py:131"
---

# Review: code — PR #434

**Verdict:** PASS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 3 findings | $0.5673 |

## Findings

### [PASS] Alias resolution in the compact step

- `resolved.model_id` is what reaches `session.compact()`, so `set_model` gets `claude-opus-5-6` instead of `opus-high`.
- The same `ResolvedModel` goes to the usage record on both the success path (`compact.py:128`) and the failure path (`compact.py:109`).
- The effort-mismatch warning now reads `resolved.effort`, which comes from the same alias table as before.
- An unknown alias would raise out of `_resolve_summary_model`, outside the `try`. The pre-run classification already rejects unknown aliases for compact steps (`classification.py:793-797`), so a normal run should not reach that.

The new tests use a real `ModelResolver` instead of a mock and patched `model_effort`. They cover both the alias-to-id case, with a name Claude does not accept, and the non-Claude fallback with its warning. The `docs/PIPELINES.md` field description matches the code when a session exists.

Reviewer: sonnet-high

### [NOTE] Other code still treats the compact model as the model that runs

With this change, a non-Claude model on a compact step no longer decides where the step runs: the Claude session writes the summary. Code outside the diff has not followed that rule:

- **Classification:** `classification.py:798-800` marks such a compact step `NON_SDK`.
- **Lazy connect:** `executor.py:913-914` does not open a session for it.
- **Verbose label:** `classification.py:444-446`, used by `executor.py:190-191`, logs `model=minimax31-flash` although that model is not used.

So if no earlier step has opened a session, for example on a resume that starts at the compact step, the step takes the prompt-only `/compact` path. That path never calls `_resolve_summary_model`, so the documented fallback and warning do not happen. I traced this by reading the code and did not run it. The classification behavior predates this PR.

Reviewer: sonnet-high

### [NOTE] Fallback usage records name no model

When the fallback applies, `resolved` and `summary_model` are both `None`, so the usage record has no `model` or `alias`. The same happens on the failure path (`compact.py:112`). This matches how a compact step with no model already behaved. The PR description's statement that compact records now hold the model id and alias does not cover this case.

If `session.current_model` is set, it is the model that wrote the summary, so `model=summary_model or restore_model` would record it.

Reviewer: sonnet-high

### Run Digest

- Response length: 2743 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 35
- Tokens — prompt / cached / cache write / completion / reasoning: 644033 / 551096 / 92917 / 13993 / not computed
- Duration: 89.8 s
- Cost: $0.57
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
