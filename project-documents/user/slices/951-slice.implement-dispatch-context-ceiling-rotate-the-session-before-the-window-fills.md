---
docType: slice-design
slice: implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills
project: squadron
parent: project-documents/user/architecture/900-slices.maintenance-and-refactoring.md
dependencies:
- 158
- 932
interfaces: []
dateCreated: 20261124
dateUpdated: 20261124
status: not_started
turns: 42
promptTokens: 3032150
cachedTokens: 2893957
cacheWriteTokens: 138129
completionTokens: 36508
durationSeconds: 402.6
costUsd: 4.250045
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-fable-5-2:
    rounds: 1
    costUsd: 4.250045400000001
    completionTokens: 36508
---

# Slice Design: implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills

## Overview

A dispatch on the pipeline's persistent SDK session is one `query()` whose agent loop can run for hundreds of requests. Nothing bounds the context of those requests. On amoeba slice 261 (run `run-20261123-p6-ca3ac353`, [issue #394](https://github.com/ecorkran/squadron/issues/394)) one implement dispatch grew from 35k to 977k tokens over 497 requests, then failed with "Prompt is too long" at 170 of 312 task items, having spent $35.23, nearly all on cache reads.

This slice gives every session dispatch three things: the context size of its requests is recorded in step metadata, a WARNING is logged when the context nears the model's window, and past a configured ceiling the dispatch stops at the next tool boundary, rotates the session and continues the same step in the fresh one.

## Value

- A long implement step finishes instead of failing at the window. The failed run above lost its session with 142 items unchecked and uncommitted work in the tree.
- Long steps cost less. Cache-read cost is proportional to context size per request; the failed run averaged about 530k tokens a request. A ceiling of 200k bounds every request at 200k.
- A run shows how close each dispatch came: peak context, window, and rotations are in the step's metadata.

## Technical Scope

Included:

- Per-request context measurement on the SDK session path, and reading the model's window from the CLI.
- A `context` block in dispatch step metadata, on success and on failure.
- A WARNING at a configured share of the window.
- A stop at the next tool boundary once a request's context passes the ceiling, followed by session rotation and continuation of the same step. This applies to every dispatch on the persistent session, including the implement step's unchecked-items continuations (`implement_progress.continue_until_finished`).
- Three config keys.
- A live probe script under `scripts/probes/`.

Excluded:

- One-shot dispatch (`_dispatch_via_agent`), SDK or otherwise, and reviews. They do not hold a session across a long agent loop.
- Usage limits (slice 950).
- Changing the CLI's automatic compaction (D1).
- Committing, stashing or otherwise touching the working tree at a rotation (D7).

## Dependencies

### Prerequisites

- Slice 158: session rotation (`SDKExecutionSession.compact`, `_reconnect`).
- Slice 932: the seed rides in the fresh session's system prompt and no turn is sent for it.
- `claude-agent-sdk` at the pinned floor or later. `get_context_usage()`, `AssistantMessage.usage` and `PostToolUse` hooks are all present in the installed 0.2.179; the implementer confirms the `>=0.2.162` floor has them or raises it.

### Interfaces Required

- `ClaudeSDKClient.get_context_usage()` for `rawMaxTokens` and `isAutoCompactEnabled`.
- `AssistantMessage.usage`, `.message_id` and `.parent_tool_use_id` on the dispatch stream.
- A `PostToolUse` hook returning `continue_: False`.
- `load_compaction_template` and `render_instructions` (`pipeline/compaction_templates.py`) with the built-in `minimal-sdk` template.

## Architecture

### Component Structure

New module `pipeline/context_ceiling.py` (pure, no client):

- `ContextLimits`: frozen dataclass holding `ceiling_tokens`, `warn_share`, `max_rotations`, read once per dispatch from config by `read_context_limits(cwd)`.
- `ContextGauge`: fed one main-agent `AssistantMessage` at a time. Tracks `last_tokens`, `peak_tokens`, distinct request count (by `message_id`), whether the WARNING has been logged, and `ceiling_reached`. Holds the window and limits for the current dispatch.
- `CeilingSignal`: one mutable flag, `stop_requested`. Created in `open_pipeline_session`, held by both the session and the hook. Both run on the one event loop; nothing crosses a thread.
- `stop_at_ceiling(signal)`: builds the `PostToolUse` hook. It returns `continue_: False` when `signal.stop_requested` is set and the hook input carries no `agent_id` (a subagent's tool calls never stop the main loop). Otherwise it returns `{}`.
- `ContextReport`: the frozen record written to metadata (see Implementation Details).

New module `pipeline/context_rotation.py`:

- `dispatch_within_ceiling(session, prompt, *, step_prompt, rotation)`: the loop that calls `session.dispatch`, and while the reply says the ceiling was reached, rotates and dispatches the rotation prompt. Returns one combined `SessionReply` plus the `ContextReport` for the whole step. `rotation` carries the rendered summary instructions, the model to restore and the limits.
- `rotation_prompt(step_prompt)`: the text sent to the fresh session (D6).

Changes to existing modules:

- `sdk_turns.DispatchTurns.collect` passes main-agent assistant messages to the gauge. `SessionReply` gains `ceiling_reached: bool = False`.
- `SDKExecutionSession` owns a `ContextGauge` (replaced on `_reconnect`, like `cost_meter`) and the `CeilingSignal`. `dispatch()` reads the window before the query, clears the signal at start, sets it when the gauge reports the ceiling, and returns `ceiling_reached`. `capture_summary()` dispatches with the stop disarmed.
- `background_shell_guard.pipeline_hooks(signal)` adds the `PostToolUse` matcher. The module's hooks stay the single list every pipeline session installs.
- `actions/dispatch.py::_dispatch_via_session` calls `dispatch_within_ceiling` in place of `session.dispatch`, and hands the same callable to `continue_until_finished`, which takes a dispatch function instead of a session.
- `config/keys.py`: three keys. `failure_kind.py`: `CONTEXT_CEILING`.

### Data Flow

1. `_dispatch_via_session` resolves the prompt, switches the model, reads `ContextLimits`, renders the rotation instructions, and calls `dispatch_within_ceiling`.
2. `session.dispatch`: if the gauge's `last_tokens` from an earlier dispatch on this session is already at or over the ceiling, it returns at once with `ceiling_reached=True` and no query sent. Otherwise it calls `get_context_usage()`, gives the gauge the window, and sends the query.
3. Each main-agent `AssistantMessage` updates the gauge: context = `input_tokens + cache_read_input_tokens + cache_creation_input_tokens`. Crossing `warn_share × window` logs one WARNING. Reaching `ceiling_tokens` sets `signal.stop_requested`.
4. The next main-thread `PostToolUse` hook call returns `continue_: False`. The CLI ends the loop and sends a non-error result. The dispatch then settles exactly as today (idle frame, background ledger).
5. `dispatch_within_ceiling` sees `ceiling_reached`, calls `session.compact(instructions, summary_model=None, restore_model=model_id)`, then dispatches `rotation_prompt(step_prompt)` on the fresh session. Replies and telemetry are combined; the summary's spend is part of the step's usage.
6. The loop ends when a dispatch returns without `ceiling_reached`. The `ContextReport` is stamped into metadata under `context`.

### State Management

- The gauge lives on the session and survives across dispatches, so context left by earlier steps counts. `_reconnect` replaces it.
- `ContextReport` is accumulated by `dispatch_within_ceiling` across rotations: peak over all sessions of the step, total requests, rotation count.
- Nothing is persisted outside step metadata. A resumed run starts a new session as it does today.

## Technical Decisions

### D1 — Automatic compaction is left as the operator set it
Status: decided

Why it did not run: `autoCompactEnabled` is `false` in the operator's `~/.claude.json`. That file is the CLI's global config, not a settings source, so `setting_sources=["project"]` does not exclude it. The design probe confirmed it: a session built with the pipeline's options reports `isAutoCompactEnabled: False`. The failed transcript has no compact boundary and the request shape shows no compaction edits.

Turning it on is not the fix:

- Automatic compaction triggers near the window. Both models probed report a 1,000,000-token window, so the session would still run at several hundred thousand tokens a request, and the cost half of the issue stays.
- It compacts in place with a generic summary. The rotate flow re-sends the step prompt, which points the agent back at the task file.
- It depends on a per-machine setting squadron does not own.

Squadron records `auto_compact_enabled` in the `context` block and changes nothing. If the CLI compacts first, the gauge sees the lower context and no rotation happens.

### D2 — The trigger is a token ceiling, not `**Commit**:` markers
Status: decided

The ceiling measures the quantity that fails and costs. Squadron cannot see a commit marker being passed without parsing the tool stream or polling git mid-dispatch, and marker spacing is unrelated to context size: the failed run made 11 commits in 977k tokens. Stopping at a tool boundary (D4) gives a clean stop without markers.

### D3 — Context size comes from per-request usage; the window comes from the CLI
Status: decided

- Context of a request: the three input fields of `AssistantMessage.usage`, main agent only (`parent_tool_use_id is None`). One request can arrive as several assistant messages with the same `message_id`; they carry the same usage, so peak and last are unaffected and the request count is by distinct id. Slice 175 D2 forbids summing per-message usage for spend; this reads it for size and sums nothing across messages.
- Window: `get_context_usage()["rawMaxTokens"]`, read after the model switch and before the query, once per dispatch. The probe showed it answers before any query has been sent. There is no table of windows in squadron and no default.
- If the call fails or returns no positive integer: one WARNING, `window_tokens` is recorded as `null`, and the warn line is not evaluated for that dispatch. The ceiling is absolute and still applies.
- Reading lives in `providers/sdk/usage.py`, the one module that knows the SDK's usage key names.

### D4 — The dispatch is stopped by a `PostToolUse` hook, not an interrupt
Status: decided

Probe result: a `PostToolUse` hook returning `{"continue_": False, "stopReason": ...}` ends the agent loop after that tool call. The result is `is_error=False`, `subtype="success"`, `stop_reason="tool_use"`, with empty result text, and the session answers the next query normally.

- `client.interrupt()` was rejected: it can land in the middle of a Bash command (a commit, a test run) and its result is an error result.
- Squadron identifies a ceiling stop by its own signal having been set, never by `stop_reason`.
- A turn that crosses the ceiling and ends without another tool call ends normally. The next dispatch on that session rotates before sending (Data Flow step 2).
- The stop is disarmed while the summary is captured.

### D5 — The summary is captured on the step's own model
Status: decided

`session.compact` is called with `summary_model=None`. The session is at the ceiling when the summary is requested; the same model reads that context from cache, and another model would pay for it uncached and may not accept it. Instructions are the `instructions` of the `minimal-sdk` template rendered with the step's params. The template's `suffix` is not sent: it tells the reader to wait, and the fresh session must continue.

### D6 — The fresh session gets the step's prompt again, behind a rotation notice
Status: decided

The summary is the seed in the system prompt (existing framing: reference, not a task). The turn sent is a fixed notice followed by the step's full resolved prompt. The notice says:

- the session was replaced to keep its context small, and the summary in the system prompt describes the work so far;
- files on disk are the record: uncommitted changes in the working tree are this step's own in-progress work, to be inspected with `git status` and `git diff` before anything else;
- checked task items are done and are not to be redone; work continues from where it stopped.

The same rotation prompt is used whether the stopped dispatch was the step's first prompt or an unchecked-items continuation. The task file tells the agent what remains.

### D7 — Uncommitted work stays in the tree
Status: decided

Nothing is committed or stashed at a rotation. Commits follow the task file's markers; a rotation commit would break that cadence, and a stash hides work from the session that must continue it. The work is on disk and the notice (D6) points at it. What the agent held only in context is carried by the summary.

### D8 — Rotations per dispatch are bounded
Status: decided

Before this slice a stuck agent ended at the window. With rotation it would not end. Two bounds:

- A fresh session whose first request is already at or over the ceiling fails the step: seed and prompt alone do not fit under it. The error names both numbers and `pipeline.context_ceiling_tokens`.
- More than `pipeline.context_max_rotations` rotations in one step fails the step.

Both fail with `FailureKind.CONTEXT_CEILING` and the `context` block. A rerun continues the step the way an unfinished implement step is rerun today.

### D9 — Configuration
Status: decided

| Key | Type | Default | Read with |
|---|---|---|---|
| `pipeline.context_ceiling_tokens` | int | 200000 | `get_positive_int_config` |
| `pipeline.context_warn_share` | float | 0.8 | `get_open_unit_interval_config` |
| `pipeline.context_max_rotations` | int | 20 | `get_positive_int_config` |

- The ceiling is absolute because the context an agent needs to work is a fixed size, not a fraction of the window. 200,000 is the standard Claude window, a size implement steps already run within. The failed run passed it within its first 21 minutes. The measurement in Success Criteria may change the number; that is a one-line default change.
- The warn line is relative because it is about the window. With the defaults it sits above the ceiling, so in normal operation it never fires: it is the alarm that the ceiling did not hold (a turn that ran long between tool boundaries, a window smaller than expected).
- If the ceiling is at or above `warn_share × window` for the dispatch's model, one WARNING at dispatch start says the ceiling cannot protect this dispatch and names the key. The ceiling is not silently lowered.
- 20 rotations is about three times what the failed run would have needed at the default ceiling (977k tokens of growth at roughly 160k per session, about 6).
- There is no off switch. A ceiling above the window is the same thing.

### Patterns and Conventions

- `ContextGauge` is pure bookkeeping, as `DispatchTurns` and `BackgroundLedger` are; tests feed it constructed messages.
- `continue_until_finished` depends on a dispatch callable, not on `SDKExecutionSession`.
- `sdk_session.py` is already over the file-size guideline; new logic goes in the two new modules and the session gains only wiring.

## Implementation Details

### Step metadata: the `context` block

Written to `ActionResult.metadata["context"]` for every session dispatch. On a provider failure it rides the exception the way `telemetry` does.

```json
{
  "window_tokens": 1000000,
  "auto_compact_enabled": false,
  "ceiling_tokens": 200000,
  "warn_tokens": 800000,
  "requests": 497,
  "peak_tokens": 203112,
  "last_tokens": 61240,
  "rotations": 6,
  "warned": false
}
```

`window_tokens`, `auto_compact_enabled` and `warn_tokens` are `null` when the window could not be read. `requests` counts main-agent requests only. No other metadata key changes.

### Log lines

- WARNING, once per session: `dispatch: step {step}: context {n} tokens is past {share} of the {window}-token window`.
- INFO, per rotation: `dispatch: step {step}: context {n} tokens reached the ceiling ({ceiling}); rotating the session (rotation {k})`.
- WARNING, once per dispatch, when the window read fails, and when the ceiling is at or above the warn line.

## Integration Points

### Provides to Other Slices

- The `context` metadata block, for run reports and `sq stats`.
- `dispatch_within_ceiling`, for any later caller that dispatches on the persistent session.

### Consumes from Other Slices

- 158 and 932 as listed. A failed reconnect during rotation marks the session unusable, as it does today; the error propagates as a provider failure for the step.

## Success Criteria

### Functional Requirements

- [ ] Every session dispatch's metadata carries the `context` block with the fields above.
- [ ] A dispatch whose context passes `warn_share × window` logs exactly one WARNING naming the step, the context and the window.
- [ ] A dispatch whose context reaches the ceiling stops at the next main-thread tool call, rotates, and continues; the step succeeds and `rotations` is at least 1.
- [ ] A subagent's tool calls and usage neither stop the dispatch nor count toward the gauge.
- [ ] A dispatch that starts on a session already over the ceiling rotates before sending its prompt.
- [ ] The summary capture is never stopped by the hook.
- [ ] An implement step that rotates during an unchecked-items continuation still ends with every item checked.
- [ ] A fresh session over the ceiling at its first request, and a step past `context_max_rotations`, each fail with `FailureKind.CONTEXT_CEILING` and a message naming the config key.
- [ ] An unreadable window logs one WARNING, records `null`, and the ceiling still rotates.
- [ ] The step's recorded usage includes the summary captures.
- [ ] Measured on one long implement step (amoeba, where the failure occurred): requests, peak and mean context per request, rotations, cost, and cost per checked task item, set beside the same figures for `run-20261123-p6-ca3ac353` (497 requests, peak 976,721, mean about 530k, $35.23, 170 items). The step finishes. Results are posted on issue #394.

### Technical Requirements

- [ ] Unit tests for `ContextGauge` (duplicate message ids, subagent messages, missing usage, warn once, ceiling), the hook (signal set and clear, `agent_id` present), and `dispatch_within_ceiling` (no rotation, several rotations, both failure bounds, telemetry combined, error mid-rotation carries spend).
- [ ] Session tests using the existing fake-client pattern in `tests/pipeline/test_sdk_session*.py`: a stream whose usage crosses the ceiling produces `ceiling_reached` and sets the signal.
- [ ] A fixture built from the real `AssistantMessage.usage` shape the probe recorded.
- [ ] `scripts/probes/context_ceiling.py` reproduces the design probe: window read before a query, per-message usage, hook stop, session usable afterwards.
- [ ] `ruff format`, `ruff check`, `pyright` clean. CHANGELOG bullet.

### Integration Requirements

- [ ] `P6`, `P56` and `P456` run unchanged with no config set.
- [ ] `sq config list` shows the three keys.

### Verification Walkthrough

Design-phase probe, already run (2026-11-24, SDK 0.2.179, bundled CLI):

```
before set_model: rawMaxTokens=1000000 isAutoCompactEnabled=False model=claude-sonnet-5-5
turn1 assistant ctx=21058 usage_present=True parent=None [ToolUseBlock]
turn1 RESULT is_error=False subtype=success stop_reason=tool_use     (hook fired: 1)
turn2 RESULT is_error=False ... "Only `echo one` ran; ... a hook reported that the context ceiling was reached"
```

After implementation:

1. Probe: `uv run python scripts/probes/context_ceiling.py` prints the same four facts.
2. Force rotations cheaply. In a scratch project with a small slice ready for Phase 6:
   ```bash
   sq config set pipeline.context_ceiling_tokens 60000
   sq run P6 <slice-index> --model haiku -v
   ```
   The log shows `reached the ceiling (60000); rotating the session (rotation 1)` followed by `seeded fresh session via system prompt (... source: compact)`, and the step completes.
3. Read the record:
   ```bash
   jq '.completed_steps[].action_results[] | select(.action_type=="dispatch") | .metadata.context' \
     ~/.config/squadron/runs/<run-id>.json
   ```
   `rotations` is 1 or more and `peak_tokens` is near 60000, not above the window.
4. Failure bound: `sq config set pipeline.context_ceiling_tokens 5000` and rerun. The step fails at once with `failure_kind: context_ceiling` and a message naming the key. Afterwards: `sq config unset pipeline.context_ceiling_tokens`.
5. Measurement: run the implement step of one long amoeba slice at the defaults, extract the `context` block and `usage` as in step 3, and post the before/after table on issue #394.

## Risk Assessment

### Technical Risks

- A rotation loses what the agent held only in context: a half-formed plan, a test failure it was about to act on.
- Parallel tool calls: the hook fires per tool, and whether the CLI finishes the rest of a parallel batch after one hook stops the loop was not probed.

### Mitigation Strategies

- The stop is at a tool boundary, the tree is untouched, the summary carries in-progress state, and the notice sends the agent to `git status` and the task file first. The low-ceiling run in the walkthrough exercises this several times on real work before the long run.
- The probe script gains a parallel-batch case. Either outcome is safe for the tree, since no tool is cut off mid-call; the case is there to record the behavior.

## Implementation Notes

### Development Approach

1. Probe script, with the parallel-batch case.
2. `context_ceiling.py` with tests; config keys.
3. Session wiring: gauge in `DispatchTurns`, window read, signal, hook, `ceiling_reached`.
4. `context_rotation.py` with tests; `continue_until_finished` takes a dispatch callable.
5. `_dispatch_via_session` integration, metadata, `FailureKind.CONTEXT_CEILING`.
6. Low-ceiling live run, then the long measurement run.

### Special Considerations

- `get_context_usage()` is a control request on the event loop; it is awaited once per dispatch, before the query, never from inside the hook.
- The hook runs for every tool call of every pipeline dispatch. It reads one flag and one key and returns.
- The window the CLI reports is taken as given. The probe saw 1,000,000 for both `claude-sonnet-5-5` and `claude-haiku-5-5`; squadron does not second-guess it.
