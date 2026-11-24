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
turns: 61
promptTokens: 6530326
cachedTokens: 6302896
cacheWriteTokens: 227326
completionTokens: 88877
durationSeconds: 899.8
costUsd: 8.454065
usageRounds: 3
pricedRounds: 3
usageByModel:
  claude-fable-5-2:
    rounds: 3
    costUsd: 8.454065200000002
    completionTokens: 88877
revision_number: 2
---

# Slice Design: implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills

## Overview

A dispatch on the pipeline's persistent SDK session is one `query()` whose agent loop can run for hundreds of requests. Nothing bounds the context of those requests. On amoeba slice 261 (run `run-20261123-p6-ca3ac353`, [issue #394](https://github.com/ecorkran/squadron/issues/394)) one implement dispatch grew from 35k to 977k tokens over 497 requests, then failed with "Prompt is too long" at 170 of 312 task items, having spent $35.23, nearly all on cache reads.

This slice gives every session dispatch three things: the context size of its requests is recorded in step metadata, a WARNING is logged when the context nears the model's window, and past a configured ceiling the dispatch stops at the next tool boundary, rotates the session and continues the same step in the fresh one.

## Value

- A long implement step finishes instead of failing at the window. The failed run above lost its session with 142 items unchecked and uncommitted work in the tree.
- Long steps cost less. Cache-read cost is proportional to context size per request; the failed run averaged about 540k tokens a request. With a 200k ceiling a request exceeds 200k only by what arrives before the next tool boundary.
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
- One-shot SDK dispatch (`providers/sdk/agent.py`), deferred to [#400](https://github.com/ecorkran/squadron/issues/400). Plan entry 44 states the problem as "one dispatch in one SDK session" and defines the rotation as "the existing rotate flow (`SDKExecutionSession.compact`)". The one-shot agent has no such session. It runs with tools only on a step that has no persistent session, for example when a pool picks an alias with no profile under the lazy default.
- Usage limits (slice 950).
- Changing the CLI's automatic compaction (D1).
- Committing, stashing or otherwise touching the working tree at a rotation (D7).
- A notice about uncommitted work on a rerun (D8, [#399](https://github.com/ecorkran/squadron/issues/399)).

## Dependencies

### Prerequisites

- Slice 158: session rotation (`SDKExecutionSession.compact`, `_reconnect`).
- Slice 932: the seed rides in the fresh session's system prompt and no turn is sent for it.
- `claude-agent-sdk>=0.2.179`. The floor in `pyproject.toml` is raised from 0.2.162 to the version the probe ran on, and `uv lock` is rerun so the lock records the new specifier.

### Interfaces Required

- `ClaudeSDKClient.get_context_usage()` for `rawMaxTokens`.
- `AssistantMessage.usage`, `.message_id` and `.parent_tool_use_id` on the dispatch stream.
- A `PostToolUse` hook returning `continue_: False`.

## Architecture

### Component Structure

New module `pipeline/context_ceiling.py` (no client, no I/O):

- `ContextGauge`: one object for the life of a pipeline session. It holds:
  - session state: `first_tokens` (the first request of the current connection), `last_tokens`, whether the WARNING has been logged, and the `window`;
  - counters for the dispatch in progress: `requests` and `peak_tokens`;
  - the stop flags `stop_requested` and `stopped`.
  
  `begin_dispatch(ceiling, warn_share)` zeroes the counters and flags. `observe(tokens, message_id)` takes one main-agent request. `reset_connection()` clears the session state when the connection is replaced.
- `stop_at_ceiling(gauge)`: builds the `PostToolUse` hook. When `gauge.stop_requested` is set and the hook input has no `agent_id`, it sets `gauge.stopped` as its last statement and returns `continue_: False`. Otherwise it returns `{}`. It reads the input with `.get`, does no I/O and raises nothing.
- `ContextReport`: the step's accumulator. `absorb(gauge)` takes the gauge's `requests` and `peak_tokens` and zeroes them on the gauge, so absorbing twice adds nothing. `rotations` is counted by the rotation loop. `to_dict()` gives the metadata block.
- `ContextCeilingError(ProviderError)` and `MAX_ROTATIONS = 20` (D8).

New module `pipeline/context_rotation.py`:

- `dispatch_within_ceiling(session, prompt, *, step_prompt, model_id, report) -> SessionReply`: the rotation loop (Data Flow).
- `rotation_prompt(step_prompt, interrupted)` (D6) and `SUMMARY_INSTRUCTIONS` (D5).

Changes to existing code:

- `providers/sdk/usage.py`: `read_context_tokens(msg: AssistantMessage) -> int | None` and `read_context_window(response: ContextUsageResponse) -> int | None` (D3). The module stays the only code that knows the SDK's usage keys. Its docstring is updated.
- `sdk_turns.py`: `DispatchTurns` receives the session's gauge as a constructor argument, as it does `cost_meter`. `collect` passes each main-agent assistant message's `read_context_tokens` to it. `SessionReply` gains `ceiling_reached: bool = False`.
- `sdk_session.py`:
  - `context_gauge: ContextGauge` is a required field. A session cannot be built without the gauge its hook reads.
  - `open_pipeline_session` creates the gauge and passes the same object to `pipeline_hooks(gauge)` and to the session. The hooks are built before the session exists, which is why the flags live on the gauge and not on the session.
  - `dispatch(prompt, *, enforce_ceiling=True)`. See Data Flow.
  - `capture_summary` calls `dispatch(instructions, enforce_ceiling=False)`.
  - `compact()` raises `ProviderError` when the summary it captured is blank, before `_reconnect`. This holds for every caller of the rotate flow.
  - `_reconnect` calls `gauge.reset_connection()` and lowers the budget (D10).
- `background_shell_guard.pipeline_hooks(gauge)` adds the `PostToolUse` matcher.
- `implement_progress.continue_until_finished(dispatch, reply, read_progress)` takes a dispatch callable (`prompt -> SessionReply`) in place of the session.
- `actions/dispatch.py`: `_dispatch_via_session` builds the `ContextReport` and the bound callable; `_finish_implementation(context, dispatch, reply)` takes the callable; `_provider_failure` adds `context_ceiling_stamp(exc)` beside the two stamps it applies today, with its signature unchanged.
- `failure_kind.py`: `FailureKind.CONTEXT_CEILING` and `context_ceiling_stamp(exc)`, in the shape of `cost_cap_stamp`.
- `replay/outcome.py`: `FailureClass.CONTEXT_CEILING` and its `_CLASS_OF_KIND` entry. Without it, classifying a run that failed this way raises `KeyError`.
- `config/keys.py`: two keys. `pyproject.toml` and `uv.lock`: the SDK floor.

### Data Flow

`_dispatch_via_session`, after the model switch, creates a `ContextReport` and binds `dispatch_within_ceiling` to the session, the step prompt, the model and the report. That callable sends the step prompt and is also what `continue_until_finished` calls.

`session.dispatch(prompt, enforce_ceiling=True)`:

1. Reads the two config values for the session's cwd, as it reads the idle timeouts, and calls `gauge.begin_dispatch`.
2. Pre-check: if `gauge.last_tokens` is at or over the ceiling, returns `ceiling_reached=True` with empty text and no query sent.
3. Reads the window (D3) and sends the query.
4. Each main-agent `AssistantMessage` goes to the gauge. Crossing `warn_share × window` logs the WARNING if this connection has not logged it. Reaching the ceiling sets `gauge.stop_requested`.
5. The next main-thread `PostToolUse` call returns `continue_: False`. The CLI finishes the tool calls already issued in that message, ends the loop and sends a non-error result.
6. The dispatch settles as any dispatch does. If a background agent is still running it waits for it, up to `pipeline.background_idle_timeout_s`, then stops it. The flag stays set until the dispatch returns, so a follow-up turn injected by a finishing agent is stopped at its first tool call too.
7. Returns `ceiling_reached = gauge.stopped`. A turn that passed the ceiling and ended without another tool call returns `False`; the next dispatch's pre-check handles it.

With `enforce_ceiling=False` (summary capture) there is no pre-check and `stop_requested` is never set. The gauge still counts the capture's requests.

`dispatch_within_ceiling`, in a loop:

8. `reply = session.dispatch(prompt)`; in a `finally`, `report.absorb(session.context_gauge)`.
9. If `ceiling_reached` is false, returns the combined reply.
10. If `gauge.first_tokens` is at or over the ceiling, or `report.rotations` equals `MAX_ROTATIONS`, raises `ContextCeilingError` (D8).
11. `session.compact(SUMMARY_INSTRUCTIONS, restore_model=model_id)`; in a `finally`, `report.absorb(session.context_gauge)`, so a capture that fails is still counted. `reset_connection()` does not touch the counters, so the capture's requests are still on the gauge when `compact()` returns.
12. `report.rotations += 1`, `prompt = rotation_prompt(step_prompt, interrupted=prompt)`, and the loop repeats.

Across the loop:

- Replies and telemetry are combined, the summary's included. A `ProviderError` leaving the loop carries the spend so far, as `continue_until_finished` does today.
- A `ClaudeSDKError` from `compact()` (a failed reconnect) is re-raised as `ProviderError` with that spend, so the step fails through `_provider_failure` with its `context` block and usage, not through the action's catch-all.
- `session.dispatch` resets the session's three background counters each time, and the capture is a dispatch. The loop sums `background_tasks_waited`, `background_tasks_stopped` and `background_shells_running` over its own dispatches and sets the session's attributes to the sums before it returns, so the step's metadata covers the whole step.

No background agent from the stopped dispatch is running when the summary is captured: the dispatch returned only after they finished or were stopped (step 6), and the capture has its own ledger.

### State Management

- The gauge lives as long as the session object, so context left by earlier steps counts. A reconnect clears its session state.
- The `ContextReport` is a local of `_dispatch_via_session` for one step.
- Nothing is persisted outside step metadata. A resumed run starts a new session as it does today.

## Technical Decisions

### D1 — Automatic compaction is left as the operator set it
Status: decided

Why it did not run is recorded in `DEVLOG.md` (20261124): `autoCompactEnabled` is `false` in the operator's `~/.claude.json`.

Is turning it on the smaller change? It is one setting and no code, and it is not enough:

- It is the operator's own setting for every Claude Code session on the machine. Squadron would be relying on, or overriding, a choice it does not own. No way to override it for one session was looked for.
- It compacts in place. The step prompt is not sent again, and the agent's rules for the step survive only as far as the CLI's summary keeps them.
- Record and warn are needed either way.
- The threshold it would use on a 1,000,000-token window was not measured, so its effect on cost is unknown.

With the ceiling at 200k, automatic compaction does not interact with it unless its threshold is lower. If the CLI compacts first, the gauge sees the lower context and no rotation happens.

### D2 — The trigger is a token ceiling, not `**Commit**:` markers
Status: decided

The ceiling measures the quantity that fails and costs. Squadron cannot see a commit marker being passed without parsing the tool stream or polling git mid-dispatch, and marker spacing is unrelated to context size: the failed run made 11 commits in 977k tokens. Stopping at a tool boundary (D4) gives a clean stop without markers.

### D3 — Context size comes from per-request usage; the window comes from the CLI
Status: decided

- This supersedes slice 175 D2 for context size only. 175 D2 says only `ResultMessage` is read and per-message usage is never read, because summing it double-counted spend. A `ResultMessage` arrives when the loop ends, which is too late to stop it. Spend is still read from `ResultMessage` alone.
- `read_context_tokens` is the sum `read_result_usage` already computes for `prompt` (175 D1), read with the existing `_usage_int` helper and key constants: `input_tokens` plus both cache fields. It is `None` when `usage` or `input_tokens` is missing, and the gauge skips the message. A missing cache key adds nothing; a malformed value warns, as `_usage_int` does today. Only main-agent messages (`parent_tool_use_id is None`) are read.
- One request arrives as several assistant messages with the same `message_id` and the same usage. Requests are counted by distinct `message_id`. A message with no `message_id` counts as its own request.
- Window: `read_context_window(await client.get_context_usage())` returns `rawMaxTokens` when it is a positive integer, else `None`. It is read once per dispatch before the query. There is no table of windows in squadron and no default.
- A window that cannot be read fails the dispatch. If the call raises, the session logs it with `logger.exception` and raises `ProviderError`; a `None` from the reader raises `ProviderError` too. The catch is `except Exception` because the SDK raises a bare `Exception` for a failed or timed-out control request. The wait is bounded by the SDK's own 60-second control-request limit.

### D4 — The dispatch is stopped by a `PostToolUse` hook, not an interrupt
Status: decided

Probed with `scripts/probes/context_ceiling.py`: a `PostToolUse` hook returning `{"continue_": False, "stopReason": ...}` ends the agent loop after that tool call. The result is `is_error=False`, `subtype="success"`, `stop_reason="tool_use"`, and the session answers the next query normally. With three parallel tool calls in one message, all three ran, the hook fired for each, and the result was the same.

- `client.interrupt()` was rejected: it can land in the middle of a Bash command (a commit, a test run) and its result is an error result.
- Squadron identifies a ceiling stop by `gauge.stopped`, never by `stop_reason`.

### D5 — The summary is captured on the step's own model, from fixed instructions
Status: decided

The rotation calls `session.compact()` with no summary model. The session is at the ceiling when the summary is requested; the same model reads that context from cache, and another model would pay for it uncached and may not accept it.

The instructions are a constant, `SUMMARY_INSTRUCTIONS`, with no placeholders: summarize the work so far for a fresh session that will continue it (what was being done, decisions made, in-progress work and files touched, what remains), and output only the summary. The `minimal-sdk` compaction template is not used. It has a `{slice}` placeholder that stays literal on a step with no slice param, and a user file of the same name would replace it.

### D6 — The fresh session gets the step's prompt again, behind a rotation notice
Status: decided

The summary is the seed in the system prompt (existing framing: reference, not a task). The turn sent is a fixed notice, then the step's full resolved prompt. The notice says:

- the session was replaced to keep its context small, and the summary in the system prompt describes the work so far;
- the working tree may hold uncommitted changes, some from this step's work before the replacement and possibly some the agent did not make; inspect `git status` and `git diff` before touching anything, and leave alone what the summary and the task file do not account for;
- checked task items are done and are not to be redone; work continues from where it stopped.

When the stopped dispatch was sent a different prompt than the step prompt (an unchecked-items continuation), that prompt follows the step prompt. Its rules (task-checker in the foreground, no ending the turn to wait, `BLOCKED:`) are not in the task file and must reach the fresh session.

### D7 — Uncommitted work stays in the tree
Status: decided

Nothing is committed or stashed at a rotation. Commits follow the task file's markers; a rotation commit would break that cadence, and a stash hides work from the session that must continue it. The work is on disk and the notice (D6) points at it. What the agent held only in context is carried by the summary.

### D8 — Rotations per dispatch are bounded
Status: decided

Before this slice a stuck agent ended at the window. With rotation it would not end. Two bounds, both checked when a dispatch returns `ceiling_reached` (Data Flow step 10):

- The connection's first request was already at or over the ceiling: prompt, or seed and prompt, do not fit under it, and a rotation cannot help. The session has made one round of tool calls by then. The error names both numbers and `pipeline.context_ceiling_tokens`.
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
- The warn line is relative because it is about the window. With the defaults it sits above the ceiling, so in normal operation it never fires: it is the alarm that the ceiling did not hold.
- There is no off switch. A ceiling above the window is the same thing.

### D10 — A fresh connection gets what is left of the run's budget
Status: decided

`open_pipeline_session` puts the run's remaining cost cap in `base_options.max_budget_usd`, and `_reconnect` builds every fresh client from `base_options`. The CLI's cost total is per connection (`SessionCostMeter` is replaced on reconnect for that reason), so today each rotated session is granted the same budget again. A step that rotates six times could spend the cap six times.

`_reconnect` lowers `base_options.max_budget_usd`, when it is set, by the replaced connection's total (`cost_meter.last_total`) before it builds the new client. A remainder of zero or less raises `BudgetExhaustedError` and no client is built. This applies to every rotation, the `compact` action's included.

## Implementation Details

### Step metadata: the `context` block

One helper, `stamp_context(metadata, report)`, writes `metadata["context"]`. `_dispatch_via_session` calls it at the call site on four of the five results it builds:

| Result | Block |
|---|---|
| `set_model` failure | none: no request was made |
| provider failure | stamped on the result `_provider_failure` returns |
| CLI-error result | stamped |
| unfinished-tasks failure | stamped |
| success | stamped |

`_provider_failure` has three other callers and takes no report.

```json
{
  "window_tokens": 1000000,
  "ceiling_tokens": 200000,
  "warn_tokens": 800000,
  "requests": 497,
  "peak_tokens": 203112,
  "last_tokens": 61240,
  "rotations": 6
}
```

`requests` counts main-agent requests by distinct `message_id`, summary captures included. The measurement's mean context is the step's recorded prompt tokens divided by it.

### Log lines

- WARNING, once per connection: `dispatch: context {n} tokens is past {share} of the {window}-token window`. A step that rotates can log it once in each connection.
- INFO, per rotation: `dispatch: context {n} tokens reached the ceiling ({ceiling}); rotating the session (rotation {k})`.

## Integration Points

### Provides to Other Slices

- Nothing. No other slice reads the `context` block yet.

### Consumes from Other Slices

- 158 and 932 as listed.

## Success Criteria

### Functional Requirements

- [ ] Every session dispatch result after the model switch carries the `context` block with the fields above.
- [ ] A connection whose context passes `warn_share × window` logs one WARNING naming the context and the window, and no second one on that connection.
- [ ] A dispatch whose context reaches the ceiling stops at the next main-thread tool call, rotates, and continues; the step succeeds and `rotations` is at least 1.
- [ ] A subagent's tool calls and usage neither stop the dispatch nor count toward the gauge.
- [ ] A dispatch that starts on a session already over the ceiling rotates before sending its prompt, the fresh session's seed is the captured summary, and `requests` counts no request twice.
- [ ] The summary capture is not stopped by the hook and not short-circuited by the pre-check. A blank summary fails the step and seeds nothing.
- [ ] A stop with a background agent running waits for the agent as any dispatch does, then rotates; the step's background counters cover every dispatch of the step.
- [ ] An implement step that rotates during an unchecked-items continuation sends the continuation prompt to the fresh session and still ends with every item checked.
- [ ] A connection over the ceiling at its first request, and a step past `MAX_ROTATIONS`, each fail with `FailureKind.CONTEXT_CEILING` and a message naming the config key.
- [ ] A window that cannot be read fails the dispatch with a provider error naming the window read.
- [ ] A reconnect that fails during a rotation fails the step with a provider failure that carries the `context` block and the spend so far.
- [ ] After a rotation the fresh client's `max_budget_usd` is the previous one less what the replaced connection spent; at zero or less the step fails with `FailureKind.COST_CAP`.
- [ ] The step's recorded usage includes the summary captures.
- [ ] Measured on one long implement step (amoeba, where the failure occurred): requests, peak and mean context per request, rotations, cost, and cost per checked task item, set beside the same figures for `run-20261123-p6-ca3ac353`. The step finishes. The peak is expected a little above the ceiling, by what arrived before the tool boundary. Results are posted on issue #394.
  - Baseline, counted from the session transcript the way the gauge counts: 497 distinct main-agent message ids (the synthetic error message excluded), context as the same three-field sum, peak 976,721, mean 541,092; $35.23; 170 items. That run had no summary captures and no subagent requests in its transcript.

### Technical Requirements

- [ ] Unit tests for `ContextGauge` (duplicate message ids, no message id, skipped message, warn once per connection, ceiling, `first_tokens`, `reset_connection` keeps the counters), `ContextReport.absorb` (twice adds nothing), `read_context_tokens` and `read_context_window`, the hook (flag set and clear, `agent_id` present), and `dispatch_within_ceiling` (no rotation, several rotations, both bounds, blank summary, continuation prompt carried, telemetry and background counters combined, capture failure still counted, reconnect failure becomes `ProviderError` with spend).
- [ ] The fake clients gain `get_context_usage` returning `rawMaxTokens`: `ScriptedClient` in `tests/pipeline/conftest.py` and `_make_client` in `tests/pipeline/test_sdk_session.py`.
- [ ] Every direct `SDKExecutionSession(...)` construction in tests passes a gauge (`tests/pipeline/test_sdk_session.py`, `tests/pipeline/conftest.py`).
- [ ] Every `AsyncMock(spec=SDKExecutionSession)` double that is dispatched through sets `context_gauge` to a real `ContextGauge`: `tests/pipeline/actions/test_dispatch_session.py`, `tests/pipeline/actions/test_dispatch_usage.py`, `tests/pipeline/test_sdk_integration.py`, `tests/pipeline/test_sdk_budget.py`, `tests/pipeline/test_sdk_wiring.py`.
- [ ] Session tests: a stream whose usage crosses the ceiling sets the flag and, after the hook stops it, returns `ceiling_reached`; `capture_summary` on a session over the ceiling sends its query; a stop with a background agent in the ledger; `compact()` with a blank summary raises before reconnecting; a window read that raises fails the dispatch.
- [ ] `tests/pipeline/test_sdk_budget.py`: the reconnect budget (D10), including the exhausted case.
- [ ] A test that the session from `open_pipeline_session` and its installed `PostToolUse` hook share one gauge.
- [ ] `tests/pipeline/test_background_shell_guard.py`: the two `pipeline_hooks()` calls pass a gauge, and the equality assertion on `options.hooks` becomes a comparison of event names and matchers, since the hook is a new closure on each call.
- [ ] `tests/pipeline/test_implement_progress.py`: the `continue_until_finished(session, ...)` calls pass a dispatch callable.
- [ ] A test that replay classification maps `FailureKind.CONTEXT_CEILING`.
- [ ] Usage fixtures use the keys `scripts/probes/context_ceiling.py` prints.
- [ ] `ruff format`, `ruff check`, `pyright` clean. CHANGELOG bullet.

### Integration Requirements

- [ ] `P6`, `P56` and `P456` run unchanged with no config set.
- [ ] `sq config list` shows the two keys.

### Verification Walkthrough

The SDK facts D3 and D4 rest on can be re-run at any time:

```bash
.venv/bin/python scripts/probes/context_ceiling.py serial --model claude-haiku-5-5
.venv/bin/python scripts/probes/context_ceiling.py parallel --model claude-haiku-5-5
```

Each prints the window before any query, the usage and `message_id` of every assistant message, the hook calls, the stopped result (`is_error: false`, `stop_reason: tool_use`) and a follow-up turn on the same session.

After implementation:

1. Use an install that has the new SDK floor. From the repo, `uv sync`; for the installed tool, `uv tool upgrade squadron-ai` once the version is released. Check with `uv pip show claude-agent-sdk` (0.2.179 or later).
2. Force rotations cheaply. In a scratch project with a small slice ready for Phase 6:
   ```bash
   sq config set pipeline.context_ceiling_tokens 60000
   sq run P6 <slice-index> --model haiku -v
   ```
   The log shows `reached the ceiling (60000); rotating the session (rotation 1)` followed by `seeded fresh session via system prompt (... source: compact)` with a non-zero character count, and the step completes.
3. Read the record:
   ```bash
   jq '.completed_steps[].action_results[] | select(.action_type=="dispatch") | .metadata.context' \
     ~/.config/squadron/runs/<run-id>.json
   ```
   `rotations` is 1 or more and `peak_tokens` is a little above 60000.
4. Failure bound: `sq config set pipeline.context_ceiling_tokens 5000` and rerun. The first request is about 21k tokens, so the dispatch stops at its first tool call and the step fails with `failure_kind: context_ceiling`, `rotations: 0`, and a message naming the key. Afterwards: `sq config unset pipeline.context_ceiling_tokens`.
5. Measurement: run the implement step of one long amoeba slice at the defaults, extract the `context` block and `usage` as in step 3, and post the before/after table on issue #394.

## Risk Assessment

### Technical Risks

- A rotation loses what the agent held only in context: a half-formed plan, a test failure it was about to act on.

### Mitigation Strategies

- The stop is at a tool boundary, the tree is untouched, the summary carries in-progress state, and the notice sends the agent to `git status` and the task file first. The low-ceiling run in the walkthrough exercises this several times on real work before the long run.

## Implementation Notes

### Development Approach

1. `read_context_tokens` and `read_context_window` in `providers/sdk/usage.py`; `context_ceiling.py`; config keys; SDK floor and lock. Tests.
2. Session wiring: the required gauge, `DispatchTurns`, window read, hook, `enforce_ceiling`, `ceiling_reached`, the blank-summary check, the reconnect budget; fake clients, session doubles and the existing test files.
3. `context_rotation.py` with tests; `continue_until_finished` and `_finish_implementation` take the dispatch callable.
4. `_dispatch_via_session` integration, `stamp_context`, `FailureKind.CONTEXT_CEILING`, replay classification.
5. Low-ceiling live run, then the long measurement run.

### Special Considerations

- `get_context_usage()` is a control request on the event loop; it is awaited once per dispatch, before the query, never from inside the hook.
- The hook runs for every tool call of every pipeline dispatch. It reads two fields and returns.
- The window the CLI reports is taken as given. The probe saw 1,000,000 for both `claude-sonnet-5-5` and `claude-haiku-5-5`.
