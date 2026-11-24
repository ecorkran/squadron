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
turns: 54
promptTokens: 4980376
cachedTokens: 4792571
cacheWriteTokens: 187717
completionTokens: 61168
durationSeconds: 636.2
costUsd: 6.409768
usageRounds: 2
pricedRounds: 2
usageByModel:
  claude-fable-5-2:
    rounds: 2
    costUsd: 6.409768200000001
    completionTokens: 61168
revision_number: 1
---

# Slice Design: implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills

## Overview

A dispatch on the pipeline's persistent SDK session is one `query()` whose agent loop can run for hundreds of requests. Nothing bounds the context of those requests. On amoeba slice 261 (run `run-20261123-p6-ca3ac353`, [issue #394](https://github.com/ecorkran/squadron/issues/394)) one implement dispatch grew from 35k to 977k tokens over 497 requests, then failed with "Prompt is too long" at 170 of 312 task items, having spent $35.23, nearly all on cache reads.

This slice gives every session dispatch three things: the context size of its requests is recorded in step metadata, a WARNING is logged when the context nears the model's window, and past a configured ceiling the dispatch stops at the next tool boundary, rotates the session and continues the same step in the fresh one.

## Value

- A long implement step finishes instead of failing at the window. The failed run above lost its session with 142 items unchecked and uncommitted work in the tree.
- Long steps cost less. Cache-read cost is proportional to context size per request; the failed run averaged about 530k tokens a request. With a 200k ceiling a request exceeds 200k only by what arrives before the next tool boundary.
- A run shows how close each dispatch came: peak context, window, and rotations are in the step's metadata.

## Technical Scope

Included:

- Per-request context measurement on the SDK session path, and reading the model's window from the CLI.
- A `context` block in dispatch step metadata.
- A WARNING at a configured share of the window.
- A stop at the next tool boundary once a request's context passes the ceiling, followed by session rotation and continuation of the same step. This applies to every dispatch on the persistent session, including the implement step's unchecked-items continuations (`implement_progress.continue_until_finished`).
- Two config keys.

Excluded:

- Non-SDK dispatch paths (plan entry 44).
- One-shot SDK dispatch (`providers/sdk/agent.py`). Its loop is as unbounded as the session's, but it has no persistent session, so none of the capture and reseed this slice builds on. Deferred to [#400](https://github.com/ecorkran/squadron/issues/400).
- Usage limits (slice 950).
- Changing the CLI's automatic compaction (D1).
- Committing, stashing or otherwise touching the working tree at a rotation (D7).
- A notice about uncommitted work on a rerun (D8, [#399](https://github.com/ecorkran/squadron/issues/399)).

## Dependencies

### Prerequisites

- Slice 158: session rotation (`capture_summary`, `seed_context`, `_reconnect`).
- Slice 932: the seed rides in the fresh session's system prompt and no turn is sent for it.
- `claude-agent-sdk>=0.2.179`. The floor in `pyproject.toml` is raised from 0.2.162 to the version the probe ran on.

### Interfaces Required

- `ClaudeSDKClient.get_context_usage()` for `rawMaxTokens` and `isAutoCompactEnabled`.
- `AssistantMessage.usage`, `.message_id` and `.parent_tool_use_id` on the dispatch stream.
- A `PostToolUse` hook returning `continue_: False`.
- `load_compaction_template` and `render_instructions` (`pipeline/compaction_templates.py`) with the built-in `minimal-sdk` template.

## Architecture

### Component Structure

New module `pipeline/context_ceiling.py` (pure, no client):

- `ContextLimits`: frozen dataclass holding `ceiling_tokens` and `warn_share`, read from config by `read_context_limits(cwd)`. `MAX_ROTATIONS = 20` is a constant here (D8).
- `ContextGauge`: one per session. `begin_dispatch(limits, window)` resets the per-dispatch counters (`requests`, `peak_tokens`). `observe(tokens, message_id)` takes one main-agent request's context size. Across dispatches it keeps `first_tokens` (the first request of this session), `last_tokens`, and whether the WARNING has been logged.
- `CeilingSignal`: two flags, `stop_requested` and `stopped`. Both the session and the hook hold the same object. Both run on the one event loop; nothing crosses a thread.
- `stop_at_ceiling(signal)`: builds the `PostToolUse` hook. When `signal.stop_requested` is set and the hook input carries no `agent_id`, it sets `signal.stopped` and returns `continue_: False`. Otherwise it returns `{}`.
- `ContextReport`: the step's accumulator. `absorb(gauge)` adds the gauge's requests for the dispatch just ended and keeps the highest peak; `rotations` is counted by the rotation loop; `to_dict()` gives the metadata block.
- `ContextCeilingError(ProviderError)`: raised for the D8 bounds and for an empty rotation summary.

New module `pipeline/context_rotation.py`:

- `dispatch_within_ceiling(session, prompt, *, step_prompt, instructions, model_id, report) -> SessionReply`: the rotation loop (Data Flow). It is private to the dispatch action.
- `rotation_prompt(step_prompt, interrupted)`: the text sent to the fresh session (D6).

Changes to existing code:

- `providers/sdk/usage.py`: `read_context_tokens(msg) -> int | None` and `read_context_window(response)`, returning the window and `isAutoCompactEnabled`, or `None`. The module stays the only code that knows the SDK's usage keys. Its docstring is updated (D3).
- `sdk_turns.py`: `DispatchTurns` receives the session's gauge as a constructor argument, as it does `cost_meter`. `collect` passes each main-agent assistant message's `read_context_tokens` to it. `SessionReply` gains `ceiling_reached: bool = False`.
- `sdk_session.py`:
  - Two fields with defaults: `context_gauge: ContextGauge` and `ceiling_signal: CeilingSignal` (`default_factory`), so sessions built directly in tests still construct.
  - `dispatch(prompt, *, enforce_ceiling=True)`. See Data Flow.
  - `capture_summary` calls `dispatch(instructions, enforce_ceiling=False)`.
  - `_reconnect` replaces the gauge, as it does `cost_meter`. The signal object is never replaced.
  - `open_pipeline_session` creates one `CeilingSignal` and passes it to both `pipeline_hooks(signal)` and the session. Invariant: the session's signal is the object the installed hook reads.
- `background_shell_guard.pipeline_hooks(signal)` adds the `PostToolUse` matcher.
- `implement_progress.continue_until_finished(dispatch, reply, read_progress)` takes a dispatch callable (`prompt -> SessionReply`) in place of the session.
- `actions/dispatch.py`: `_dispatch_via_session` builds the `ContextReport` and the bound callable; `_finish_implementation(context, dispatch, reply)` takes the callable; `_provider_failure` applies `context_ceiling_stamp`.
- `failure_kind.py`: `FailureKind.CONTEXT_CEILING` and `context_ceiling_stamp(exc)`, in the shape of `cost_cap_stamp`.
- `replay/outcome.py`: `FailureClass.CONTEXT_CEILING` and its `_CLASS_OF_KIND` entry. Without it, classifying a run that failed this way raises `KeyError`.
- `config/keys.py`: two keys. `pyproject.toml`: the SDK floor.

### Data Flow

`_dispatch_via_session`, after the model switch:

1. Renders the rotation instructions (D5) off the event loop, creates a `ContextReport`, and binds `dispatch_within_ceiling` to the session, the step prompt, the instructions, the model and the report. That callable sends the step prompt and is also what `continue_until_finished` calls.

`session.dispatch(prompt, enforce_ceiling=True)`:

2. Reads `ContextLimits` and clears both signal flags.
3. Pre-check: if the gauge's `last_tokens` is at or over the ceiling, returns `ceiling_reached=True` with empty text and no query sent.
4. Calls `get_context_usage()` (D3), then `gauge.begin_dispatch(limits, window)`, then sends the query.
5. Each main-agent `AssistantMessage` goes to the gauge. Crossing `warn_share × window` logs the WARNING if this session has not logged it. Reaching the ceiling sets `signal.stop_requested`.
6. The next main-thread `PostToolUse` call returns `continue_: False`. The CLI finishes the tool calls already issued in that message, ends the loop and sends a non-error result.
7. The dispatch settles as any dispatch does. If a background agent is still running it waits for it, up to `pipeline.background_idle_timeout_s`, then stops it. The signal stays set until the dispatch returns, so a follow-up turn injected by a finishing agent is stopped at its first tool call too.
8. Returns `ceiling_reached = signal.stopped`. A turn that passed the ceiling and ended without another tool call returns `False`; the next dispatch's pre-check handles it.

With `enforce_ceiling=False` (summary capture) steps 3 and the signal are skipped: no pre-check, and `stop_requested` is never set. The gauge still counts the capture's requests.

`dispatch_within_ceiling`, in a loop:

9. `reply = session.dispatch(prompt)`; in a `finally`, `report.absorb(session.context_gauge)`.
10. If `ceiling_reached` is false, returns the combined reply.
11. If the gauge's `first_tokens` is at or over the ceiling, or `report.rotations` equals `MAX_ROTATIONS`, raises `ContextCeilingError` (D8).
12. `summary = session.capture_summary(instructions)`, then `report.absorb(session.context_gauge)` before the gauge is replaced. Blank summary text raises `ContextCeilingError`; the session is not reseeded with nothing.
13. `session.seed_context(summary.text, SeedSource.COMPACT)`, `session.set_model(model_id)`, `report.rotations += 1`.
14. `prompt = rotation_prompt(step_prompt, interrupted=prompt)` and the loop repeats.

Replies and telemetry are combined across the loop, the summary's included. A `ProviderError` leaving the loop carries the spend so far, as `continue_until_finished` does today.

No background agent from the stopped dispatch is running when the summary is captured: the dispatch returned only after they finished or were stopped (step 7), and the capture has its own ledger.

### State Management

- The gauge lives on the session and survives across dispatches, so context left by earlier steps counts. `_reconnect` replaces it.
- The `ContextReport` lives in `_dispatch_via_session` for one step. Every result that method builds after the model switch can reach it.
- Nothing is persisted outside step metadata. A resumed run starts a new session as it does today.

## Technical Decisions

### D1 — Automatic compaction is left as the operator set it
Status: decided

Why it did not run is recorded in `DEVLOG.md` (20261124): `autoCompactEnabled` is `false` in the operator's `~/.claude.json`. Squadron does not turn it on. It triggers near the window, which the CLI reports as 1,000,000 tokens, so the cost half of the issue would stay. Squadron records `auto_compact_enabled` in the `context` block.

### D2 — The trigger is a token ceiling, not `**Commit**:` markers
Status: decided

The ceiling measures the quantity that fails and costs. Squadron cannot see a commit marker being passed without parsing the tool stream or polling git mid-dispatch, and marker spacing is unrelated to context size: the failed run made 11 commits in 977k tokens. Stopping at a tool boundary (D4) gives a clean stop without markers.

### D3 — Context size comes from per-request usage; the window comes from the CLI
Status: decided

- This supersedes slice 175 D2 for context size only. 175 D2 says only `ResultMessage` is read and per-message usage is never read, because summing it double-counted spend. A `ResultMessage` arrives when the loop ends, which is too late to stop it. Spend is still read from `ResultMessage` alone. The `providers/sdk/usage.py` docstring is changed to say so.
- Context of a request: `input_tokens + cache_read_input_tokens + cache_creation_input_tokens` from `AssistantMessage.usage`, main agent only (`parent_tool_use_id is None`). `read_context_tokens` returns `None` when `usage` or `input_tokens` is missing, and the gauge skips the message.
- One request arrives as several assistant messages with the same `message_id` and the same usage (probe 2 below). Requests are counted by distinct `message_id`. A message with no `message_id` counts as its own request.
- Window: `get_context_usage()["rawMaxTokens"]`, read once per dispatch before the query. The probe showed it answers before any query has been sent. There is no table of windows in squadron and no default.
- If the call raises, or returns no positive integer: one WARNING for that dispatch, the window is recorded as `null`, and the warn line is not evaluated. The ceiling is absolute and still applies. The catch is `except Exception` with a comment, because the SDK raises a bare `Exception` for a failed or timed-out control request, as the existing `set_model` and `interrupt` catches note. The wait is bounded by the SDK's own 60-second control-request limit.

### D4 — The dispatch is stopped by a `PostToolUse` hook, not an interrupt
Status: decided

Probe result: a `PostToolUse` hook returning `{"continue_": False, "stopReason": ...}` ends the agent loop after that tool call. The result is `is_error=False`, `subtype="success"`, `stop_reason="tool_use"`, and the session answers the next query normally. With three parallel tool calls in one message, all three ran, the hook fired for each, and the result was the same.

- `client.interrupt()` was rejected: it can land in the middle of a Bash command (a commit, a test run) and its result is an error result.
- Squadron identifies a ceiling stop by `signal.stopped`, never by `stop_reason`.

### D5 — The summary is captured on the step's own model
Status: decided

The rotation calls `capture_summary` and `seed_context` itself, not `compact()`, so it can check the summary and read the gauge between the two. No summary model is passed. The session is at the ceiling when the summary is requested; the same model reads that context from cache, and another model would pay for it uncached and may not accept it. Instructions are the `instructions` of the `minimal-sdk` template rendered with the step's params. The template's `suffix` is not sent: it tells the reader to wait, and the fresh session must continue.

### D6 — The fresh session gets the step's prompt again, behind a rotation notice
Status: decided

The summary is the seed in the system prompt (existing framing: reference, not a task). The turn sent is a fixed notice, then the step's full resolved prompt. The notice says:

- the session was replaced to keep its context small, and the summary in the system prompt describes the work so far;
- files on disk are the record: uncommitted changes in the working tree are this step's own in-progress work, to be inspected with `git status` and `git diff` before anything else;
- checked task items are done and are not to be redone; work continues from where it stopped.

When the stopped dispatch was sent a different prompt than the step prompt (an unchecked-items continuation), that prompt follows the step prompt. Its rules (task-checker in the foreground, no ending the turn to wait, `BLOCKED:`) are not in the task file and must reach the fresh session.

### D7 — Uncommitted work stays in the tree
Status: decided

Nothing is committed or stashed at a rotation. Commits follow the task file's markers; a rotation commit would break that cadence, and a stash hides work from the session that must continue it. The work is on disk and the notice (D6) points at it. What the agent held only in context is carried by the summary.

### D8 — Rotations per dispatch are bounded
Status: decided

Before this slice a stuck agent ended at the window. With rotation it would not end. Two bounds, both checked when a dispatch returns `ceiling_reached` (Data Flow step 11):

- The session's first request was already at or over the ceiling: prompt, or seed and prompt, do not fit under it, and a rotation cannot help. The session has made one round of tool calls by then. The error names both numbers and `pipeline.context_ceiling_tokens`.
- The step has already rotated `MAX_ROTATIONS` (20) times. That is about three times what the failed run would have needed at the default ceiling (977k tokens of growth at roughly 160k per session, about 6).

Both raise `ContextCeilingError`, which `_provider_failure` stamps as `FailureKind.CONTEXT_CEILING`.

A rerun after either failure, or after a run killed during a rotation, gets the plain step prompt and finds the step's uncommitted work in the tree with no notice about it. That is what a rerun after any failed implement step gets today. Changing it is [#399](https://github.com/ecorkran/squadron/issues/399).

### D9 — Configuration
Status: decided

| Key | Type | Default | Read with |
|---|---|---|---|
| `pipeline.context_ceiling_tokens` | int | 200000 | `get_positive_int_config` |
| `pipeline.context_warn_share` | float | 0.8 | `get_open_unit_interval_config` |

- The ceiling is absolute because the context an agent needs to work is a fixed size, not a fraction of the window. 200,000 is a choice, not a measured optimum: one fifth of the window the CLI reports, at which the failed run would have rotated about six times. The measurement in Success Criteria may change the number; that is a one-line default change.
- The warn line is relative because it is about the window. With the defaults it sits above the ceiling, so in normal operation it never fires: it is the alarm that the ceiling did not hold (a turn that ran long between tool boundaries, a window smaller than expected).
- If the ceiling is at or above `warn_share × window` for the dispatch's model, one WARNING at dispatch start says the ceiling cannot protect this dispatch and names the key. The ceiling is not silently lowered.
- There is no off switch. A ceiling above the window is the same thing.

### Patterns and Conventions

- `ContextGauge` is pure bookkeeping, as `DispatchTurns` and `BackgroundLedger` are; tests feed it numbers.
- `sdk_session.py` is already over the file-size guideline; new logic goes in the two new modules and the session gains only wiring.

## Implementation Details

### Step metadata: the `context` block

One helper, `stamp_context(metadata, report)`, writes `metadata["context"]`. `_dispatch_via_session` calls it on four of the five results it builds:

| Result | Block |
|---|---|
| `set_model` failure | none: no request was made |
| provider failure (`_provider_failure`) | stamped on the returned result's metadata |
| CLI-error result | stamped |
| unfinished-tasks failure | stamped |
| success | stamped |

The report is a local in `_dispatch_via_session`, so the failure path needs no attribute on the exception.

```json
{
  "window_tokens": 1000000,
  "auto_compact_enabled": false,
  "ceiling_tokens": 200000,
  "warn_tokens": 800000,
  "requests": 497,
  "peak_tokens": 203112,
  "last_tokens": 61240,
  "rotations": 6
}
```

`window_tokens`, `auto_compact_enabled` and `warn_tokens` are `null` when the window could not be read. `requests` counts main-agent requests, summary captures included; the measurement's mean context is the step's recorded prompt tokens divided by it.

### Log lines

- WARNING, once per session: `dispatch: context {n} tokens is past {share} of the {window}-token window`. A step that rotates can log it once in each session.
- INFO, per rotation: `dispatch: context {n} tokens reached the ceiling ({ceiling}); rotating the session (rotation {k})`.
- WARNING, once per dispatch, when the window read fails, and when the ceiling is at or above the warn line.

## Integration Points

### Provides to Other Slices

- The `context` metadata block, for run reports and `sq stats`.

### Consumes from Other Slices

- 158 and 932 as listed. A failed reconnect during rotation marks the session unusable, as it does today; the error propagates as a provider failure for the step.

## Success Criteria

### Functional Requirements

- [ ] Every session dispatch result after the model switch carries the `context` block with the fields above.
- [ ] A session whose context passes `warn_share × window` logs one WARNING naming the context and the window, and no second one in that session.
- [ ] A dispatch whose context reaches the ceiling stops at the next main-thread tool call, rotates, and continues; the step succeeds and `rotations` is at least 1.
- [ ] A subagent's tool calls and usage neither stop the dispatch nor count toward the gauge.
- [ ] A dispatch that starts on a session already over the ceiling rotates before sending its prompt, and the fresh session's seed is the captured summary, not empty.
- [ ] The summary capture is not stopped by the hook and not short-circuited by the pre-check. A blank summary fails the step with `FailureKind.CONTEXT_CEILING`.
- [ ] A stop with a background agent running waits for the agent as any dispatch does, then rotates.
- [ ] An implement step that rotates during an unchecked-items continuation sends the continuation prompt to the fresh session and still ends with every item checked.
- [ ] A session over the ceiling at its first request, and a step past `MAX_ROTATIONS`, each fail with `FailureKind.CONTEXT_CEILING` and a message naming the config key.
- [ ] An unreadable window logs one WARNING, records `null`, and the ceiling still rotates.
- [ ] The step's recorded usage includes the summary captures.
- [ ] Measured on one long implement step (amoeba, where the failure occurred): requests, peak and mean context per request, rotations, cost, and cost per checked task item, set beside the same figures for `run-20261123-p6-ca3ac353` (497 requests, peak 976,721, mean about 530k, $35.23, 170 items). The step finishes. The peak is expected a little above the ceiling, by what arrived before the tool boundary. Results are posted on issue #394.

### Technical Requirements

- [ ] Unit tests for `ContextGauge` (duplicate message ids, no message id, missing usage, warn once per session, ceiling, `first_tokens`), `read_context_tokens` and `read_context_window`, the hook (signal set and clear, `agent_id` present), and `dispatch_within_ceiling` (no rotation, several rotations, both bounds, blank summary, continuation prompt carried, telemetry combined, error mid-rotation carries spend).
- [ ] The fake clients gain `get_context_usage` returning `rawMaxTokens` and `isAutoCompactEnabled`: `ScriptedClient` in `tests/pipeline/conftest.py` and `_make_client` in `tests/pipeline/test_sdk_session.py`. Without it every existing session test takes the unreadable-window path.
- [ ] Session tests: a stream whose usage crosses the ceiling sets the signal and, after the hook stops it, returns `ceiling_reached`; `capture_summary` on a session over the ceiling sends its query; a stop with a background agent in the ledger.
- [ ] A test that a session from `open_pipeline_session` holds the signal its installed `PostToolUse` hook reads.
- [ ] `tests/pipeline/test_background_shell_guard.py`: the two `pipeline_hooks()` calls pass a signal, and the equality assertion on `options.hooks` becomes a comparison of event names and matchers, since the hook is a new closure on each call.
- [ ] `tests/pipeline/test_implement_progress.py`: the five `continue_until_finished(session, ...)` calls pass a dispatch callable.
- [ ] A test that replay classification maps `FailureKind.CONTEXT_CEILING`.
- [ ] Usage fixtures use the keys the probe recorded.
- [ ] `ruff format`, `ruff check`, `pyright` clean. CHANGELOG bullet.

### Integration Requirements

- [ ] `P6`, `P56` and `P456` run unchanged with no config set.
- [ ] `sq config list` shows the two keys.

### Verification Walkthrough

Design-phase probes, already run (2026-11-24, SDK 0.2.179, bundled CLI, pipeline session options):

```
probe 1
before set_model: rawMaxTokens=1000000 isAutoCompactEnabled=False model=claude-sonnet-5-5
turn1 assistant ctx=21058 parent=None [ToolUseBlock]
turn1 RESULT is_error=False subtype=success stop_reason=tool_use     (hook fired: 1)
turn2 RESULT is_error=False ... "Only `echo one` ran; ... a hook reported that the context ceiling was reached"

probe 2 (three parallel Bash calls in one message)
turn1 assistant id=msg_011ChMm1u94ZAssB9VVeopvZ parent=None [ToolUseBlock]
      {input_tokens: 2, cache_read_input_tokens: 11384, cache_creation_input_tokens: 7600, output_tokens: 20}
      (three messages, same id, same usage)
      usage keys: cache_creation, cache_creation_input_tokens, cache_read_input_tokens,
                  inference_geo, input_tokens, output_tokens, service_tier, speed
hook PostToolUse tool=Bash agent_id=None    (three times; all three tool results arrived)
turn1 RESULT is_error=False subtype=success stop_reason=tool_use
```

After implementation:

1. Force rotations cheaply. In a scratch project with a small slice ready for Phase 6:
   ```bash
   sq config set pipeline.context_ceiling_tokens 60000
   sq run P6 <slice-index> --model haiku -v
   ```
   The log shows `reached the ceiling (60000); rotating the session (rotation 1)` followed by `seeded fresh session via system prompt (... source: compact)` with a non-zero character count, and the step completes.
2. Read the record:
   ```bash
   jq '.completed_steps[].action_results[] | select(.action_type=="dispatch") | .metadata.context' \
     ~/.config/squadron/runs/<run-id>.json
   ```
   `rotations` is 1 or more and `peak_tokens` is a little above 60000.
3. Failure bound: `sq config set pipeline.context_ceiling_tokens 5000` and rerun. The first request is about 21k tokens, so the dispatch stops at its first tool call and the step fails with `failure_kind: context_ceiling`, `rotations: 0`, and a message naming the key. Afterwards: `sq config unset pipeline.context_ceiling_tokens`.
4. Measurement: run the implement step of one long amoeba slice at the defaults, extract the `context` block and `usage` as in step 2, and post the before/after table on issue #394.

## Risk Assessment

### Technical Risks

- A rotation loses what the agent held only in context: a half-formed plan, a test failure it was about to act on.

### Mitigation Strategies

- The stop is at a tool boundary, the tree is untouched, the summary carries in-progress state, and the notice sends the agent to `git status` and the task file first. The low-ceiling run in the walkthrough exercises this several times on real work before the long run.

## Implementation Notes

### Development Approach

1. `read_context_tokens` and `read_context_window` in `providers/sdk/usage.py`; `context_ceiling.py`; config keys; SDK floor. Tests.
2. Session wiring: the gauge passed to `DispatchTurns`, window read, signal, hook, `enforce_ceiling`, `ceiling_reached`; fake clients and the two existing test files.
3. `context_rotation.py` with tests; `continue_until_finished` and `_finish_implementation` take the dispatch callable.
4. `_dispatch_via_session` integration, `stamp_context`, `FailureKind.CONTEXT_CEILING`, replay classification.
5. Low-ceiling live run, then the long measurement run.

### Special Considerations

- `get_context_usage()` is a control request on the event loop; it is awaited once per dispatch, before the query, never from inside the hook.
- The hook runs for every tool call of every pipeline dispatch. It reads two fields and returns.
- The window the CLI reports is taken as given. The probe saw 1,000,000 for both `claude-sonnet-5-5` and `claude-haiku-5-5`; squadron does not second-guess it.
