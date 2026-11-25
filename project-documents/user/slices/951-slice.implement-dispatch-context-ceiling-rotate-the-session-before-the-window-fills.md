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
dateUpdated: 20261125
status: complete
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

A dispatch on the pipeline's persistent SDK session is one `query()` whose agent loop can run for hundreds of requests. Nothing bounds the context of those requests. On amoeba slice 261 (run `run-20261123-p6-ca3ac353`, [issue #394](https://github.com/ecorkran/squadron/issues/394)) one implement dispatch grew from 35k to 977k tokens over 497 requests, then failed with "Prompt is too long" at 170 of 312 task items, having spent $35.23, nearly all on cache reads. Amoeba slice 262 (`run-20261124-p6-f50a3496`) failed the same way after 556 turns and $39.50.

This slice gives every session dispatch three things:

- the context size of its requests is recorded in step metadata;
- a WARNING is logged when the context nears the model's window;
- the session is rotated before the window fills, and the same step continues in the fresh one. Past a rotate line the rotation waits for the agent's next commit. Past a higher ceiling it happens at the next tool call.

## Value

- A long implement step finishes instead of failing at the window. The first failed run lost its session with 142 items unchecked and uncommitted work in the tree.
- Long steps cost less. Cache-read cost is proportional to context size per request; the first failed run averaged about 540k tokens a request. With the rotate line at 200k, context stays above it only until the next commit, and that run committed about every 90k tokens.
- A rotation normally lands right after a commit, when the agent holds the least in context.
- A run shows how close each dispatch came: peak and mean context, window, and rotations are in the step's metadata.

## Technical Scope

Included:

- Per-request context measurement on the SDK session path, and reading the model's window from the CLI.
- A `context` block in dispatch step metadata.
- A WARNING at a configured share of the window.
- Session rotation and continuation of the same step: at the first commit after a request's context passes the rotate line, or at the next tool call once it passes the ceiling. This applies to every dispatch that goes through `_dispatch_via_session`, including the implement step's unchecked-items continuations (`implement_progress.continue_until_finished`).
- Three config keys.

Excluded:

- Non-SDK dispatch paths (plan entry 44).
- One-shot SDK dispatch (`providers/sdk/agent.py`), deferred to [#400](https://github.com/ecorkran/squadron/issues/400). Plan entry 44 states the problem as "one dispatch in one SDK session" and defines the rotation as "the existing rotate flow (`SDKExecutionSession.compact`)". The one-shot agent has no such session. It runs with tools only on a step that has no persistent session, for example when a pool picks an alias with no profile under the lazy default.
- The `summary` and `compact` steps. They reach the session through `capture_summary` and `compact`, not `_dispatch_via_session`. They are single short turns, they carry no `context` block, and neither line stops them. Their captures skip the limits and window reads (Data Flow), so a failed window read or a misconfigured rotate line does not fail them either.
- Usage limits (slice 950).
- The CLI's automatic compaction (D1).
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
- `head_stamp.read_head(cwd)`, which returns the sha HEAD names, or `None` when git cannot say.
- `compaction_templates.load_compaction_template` and `render_instructions`, and the `compact.template` config key.

## Architecture

### Component Structure

New module `pipeline/context_ceiling.py` (no client):

- `ContextLimits`: the rotate line, the ceiling and the warn share for one dispatch, read from config (D9).
- `ContextGauge`: one object for the life of a pipeline session. It holds:
  - session state: `first_tokens` (the first request of the current connection), `last_tokens`, whether the WARNING has been logged, the `window`, `head` (the last sha the hook or the session read), and whether an unreadable HEAD has been logged;
  - for the dispatch in progress: its `ContextLimits`, `requests`, `peak_tokens`, `tokens_sum`, and the set of message ids already counted;
  - the flags `rotate_wanted` (a request passed the rotate line), `stop_requested` (a request passed the ceiling), `stopped`, and `stop_cause` (`RotationCause.COMMIT` or `RotationCause.CEILING`).

  `begin_dispatch(limits, head)` stores the limits and the sha, and zeroes the counters, the id set and the flags. `observe(tokens, message_id)` takes one main-agent request and sets `rotate_wanted` or `stop_requested`. `reset_connection()` clears the session state when the connection is replaced.
- `rotation_hook(gauge, cwd)`: builds the `PostToolUse` hook (D4).
- `ContextReport`: the step's accumulator. `absorb(gauge)` takes the gauge's `requests`, `peak_tokens` and `tokens_sum` and zeroes them on the gauge, so absorbing twice adds nothing. `rotations` and `ceiling_rotations` are counted by the rotation loop. It also totals the session's background counters over every call of the step. `to_dict()` gives the metadata block. It lives in its own module, `pipeline/context_report.py`, with `stamp_context` (moved there after the code review, for file size).
- `MAX_ROTATIONS = 20` (D8). `ContextCeilingError(ProviderError)` lives in `providers/errors.py` beside `BudgetExhaustedError`, so `failure_kind.py` does not depend on this module.

New module `pipeline/context_rotation.py`:

- `dispatch_within_ceiling(session, prompt, *, step_prompt, instructions, model_id, report) -> SessionReply`: the rotation loop (Data Flow).
- `rotation_prompt(step_prompt, interrupted)` (D6), `rotation_instructions(params, cwd)` and `ROTATION_KEEP` (D5).

Changes to existing code:

- `providers/sdk/usage.py`: `read_context_tokens(msg: AssistantMessage) -> tuple[int | None, bool]` and `read_context_window(response: ContextUsageResponse) -> int | None` (D3). The module stays the only code that knows the SDK's usage keys. Its docstring is updated.
- `sdk_turns.py`: `DispatchTurns` receives the session's gauge as a constructor argument, as it does `cost_meter`. `collect` passes each main-agent assistant message's `read_context_tokens` to it. `SessionReply` gains `ceiling_reached: bool = False`.
- `sdk_session.py`:
  - `context_gauge: ContextGauge` is a required field. A session cannot be built without the gauge its hook reads.
  - `open_pipeline_session` creates the gauge, builds the hook with `rotation_hook(gauge, cwd)`, and passes the hook to `pipeline_hooks(post_tool_use)` and the gauge to the session. The hooks are built before the session exists, which is why the flags live on the gauge and not on the session.
  - `dispatch(prompt, *, enforce_ceiling=True)`. See Data Flow.
  - `capture_summary` calls `dispatch(instructions, enforce_ceiling=False)`.
  - `_reconnect` calls `gauge.reset_connection()` and lowers the budget (D10).
  - `compact()` attaches the capture's telemetry to a `ProviderError` from `_reconnect` (D10).
- `background_shell_guard.pipeline_hooks(post_tool_use)` adds the `PostToolUse` matcher, with no tool filter. It takes the built hook, not the gauge, so `background_shell_guard` does not import `context_ceiling`, which imports `BASH_TOOL` from it.
- `implement_progress.continue_until_finished(dispatch, reply, read_progress)` takes a dispatch callable (`prompt -> SessionReply`) in place of the session.
- `actions/dispatch.py`: `_dispatch_via_session` builds the `ContextReport`, renders the rotation instructions and binds the callable; `_finish_implementation(context, dispatch, reply)` takes the callable; `_provider_failure` adds `context_ceiling_stamp(exc)` beside the two stamps it applies today, with its signature unchanged.
- `actions/compact.py`: a `BudgetExhaustedError` from `session.compact()` is stamped with `cost_cap_stamp` (D10).
- `failure_kind.py`: `FailureKind.CONTEXT_CEILING` and `context_ceiling_stamp(exc)`, in the shape of `cost_cap_stamp`.
- `replay/outcome.py`: `FailureClass.CONTEXT_CEILING` and its `_CLASS_OF_KIND` entry. Without it, classifying a run that failed this way raises `KeyError`.
- `config/keys.py`: three keys. `pyproject.toml` and `uv.lock`: the SDK floor.

### Data Flow

`_dispatch_via_session`, after the model switch, creates a `ContextReport`, renders the rotation instructions (D5) off the event loop, and binds `dispatch_within_ceiling` to the session, the step prompt, the instructions, the model and the report. That callable sends the step prompt and is also what `continue_until_finished` calls.

`session.dispatch(prompt, enforce_ceiling=True)`:

1. Reads the three config values for the session's cwd, as it reads the idle timeouts. A rotate line above the ceiling raises `ProviderError` naming both keys. Reads HEAD off the event loop and calls `gauge.begin_dispatch(limits, head)`.
2. Pre-check: if `gauge.last_tokens` is at or over the ceiling, returns `ceiling_reached=True` with empty text and no query sent. The rotate line is not checked here.
3. Reads the window (D3) and sends the query.
4. Each main-agent `AssistantMessage` goes to the gauge. Crossing `warn_share × window` logs the WARNING if this connection has not logged it. Passing the rotate line sets `gauge.rotate_wanted`. Reaching the ceiling sets `gauge.stop_requested`.
5. The hook runs after every tool call (D4). It returns `continue_: False` at the first main-thread Bash call that moved HEAD while `rotate_wanted` is set, or at the first main-thread tool call while `stop_requested` is set. The CLI finishes the tool calls already issued in that message, ends the loop and sends a non-error result.
6. The dispatch settles as any dispatch does. If a background agent is still running it waits for it, up to `pipeline.background_idle_timeout_s`, then stops it. The flags stay set until the dispatch returns, so a follow-up turn injected by a finishing agent is stopped at its first tool call too.
7. Returns `ceiling_reached = gauge.stopped`. A turn that passed the ceiling and ended without another tool call returns `False`; the next dispatch's pre-check handles it.

With `enforce_ceiling=False` (summary capture) there is no limits read, HEAD read, pre-check or window read, and `rotate_wanted` and `stop_requested` are never set. The gauge still counts the capture's requests.

`dispatch_within_ceiling`, in a loop. `caller_prompt` is the prompt it was called with and is never reassigned; `prompt` starts equal to it:

8. `reply = session.dispatch(prompt)`; in a `finally`, `report.absorb(session.context_gauge)`.
9. If `ceiling_reached` is false, returns the combined reply.
10. Notes the cause before anything else resets the gauge: `gauge.stop_cause`, or `CEILING` when it is unset (the pre-check returned without a query). If `gauge.first_tokens` is at or over the ceiling, or `report.rotations` equals `MAX_ROTATIONS`, raises `ContextCeilingError` (D8).
11. `summary = session.capture_summary(instructions)`; in a `finally`, `report.absorb(session.context_gauge)`, so a capture that fails is still counted. The capture's telemetry and background counters are added to the loop's totals as soon as it returns. Blank summary text raises `ContextCeilingError`; the session is not reseeded with nothing.
12. `session.seed_context(summary.text, SeedSource.COMPACT)`, then `session.set_model(model_id)`.
13. `report.rotations += 1`, and `report.ceiling_rotations += 1` when the cause noted in step 10 is `CEILING`. `prompt = rotation_prompt(step_prompt, interrupted=caller_prompt)`, and the loop repeats.

Across the loop:

- The combined reply's text is the text of the dispatches that sent `prompt`, in order. The summary's text is never part of it: it is agent state, not the step's reply, and the reply feeds `apply_reply_contract` and later summary steps. Telemetry is combined over every dispatch, the captures included.
- A `ProviderError` leaving the loop carries the spend so far, as `continue_until_finished` does today. That includes a capture that already returned when `seed_context` or `set_model` then fails.
- Any exception from `seed_context` (a failed reconnect, including the bare `Exception` the SDK raises for a timed-out control request) is re-raised as `ProviderError` with that spend, so the step fails through `_provider_failure` with its `context` block and usage, not through the action's catch-all.
- `session.dispatch` resets the session's three background counters each time, and the capture is a dispatch. The loop sums `background_tasks_waited`, `background_tasks_stopped` and `background_shells_running` over its own dispatches and sets the session's attributes to the sums before it returns, so the step's metadata covers the whole step.

No background agent from the stopped dispatch is running when the summary is captured: the dispatch returned only after they finished or were stopped (step 6), and the capture has its own ledger.

### State Management

- The gauge lives as long as the session object, so context left by earlier steps counts. A reconnect clears its session state.
- The `ContextReport` is a local of `_dispatch_via_session` for one step.
- Nothing is persisted outside step metadata. A resumed run starts a new session as it does today.

## Technical Decisions

### D1 — The CLI's automatic compaction is not used
Status: decided (Project Manager, 2026-11-24)

It did not run on the failed dispatches because `autoCompactEnabled` is `false` in the operator's `~/.claude.json` (`DEVLOG.md`, 20261124). That setting is deliberate and squadron does not change or depend on it:

- It exists only in Claude Code. Squadron's rotation is the same on every provider that has a session.
- It does not use squadron's summary templates. What survives is whatever the CLI keeps.

If an operator turns it on and the CLI compacts first, the gauge sees the lower context and no rotation happens.

### D2 — Two lines: rotate at the next commit, and at the next tool call past the ceiling
Status: decided (Project Manager, 2026-11-24)

A single ceiling fires at whatever tool call follows it, which can be the middle of a failing-test hunt or a change that spans files. What the agent holds only in context at that moment survives only as far as the summary catches it. So there are two lines:

- **Rotate line** (`pipeline.context_rotate_tokens`). Once a request's context passes it, the session is rotated at the agent's next commit. Right after a commit a task group is done and the tree holds little or nothing in progress.
- **Ceiling** (`pipeline.context_ceiling_tokens`). Once a request's context passes it, the session is rotated at the next tool call whatever the agent is doing. It is the backstop for a stretch with no commit.

How a commit is seen: the hook reads HEAD after each main-thread Bash call and compares it with the last sha it saw (D4). Any move of HEAD counts. Squadron does not parse the command text. A checkout or reset also moves HEAD; in an implement step those are rare, and a rotation there costs no more than one at the ceiling.

Commit spacing is fine-grained enough for this: the first failed run made 11 commits in 977k tokens, about one per 90k. A step that never commits (a design or tasks dispatch) is untouched by the rotate line and is bounded by the ceiling alone.

The rotate line is not applied at the start of a dispatch. An agent that ended its turn with unchecked items has not reached a commit, and the continuation dispatch rotates at its next one.

### D3 — Context size comes from per-request usage; the window comes from the CLI
Status: decided

- This supersedes slice 175 D2 for context size only. 175 D2 says only `ResultMessage` is read and per-message usage is never read, because summing it double-counted spend. A `ResultMessage` arrives when the loop ends, which is too late to stop it. Spend is still read from `ResultMessage` alone.
- `read_context_tokens` is the sum `read_result_usage` already computes for `prompt` (175 D1), read with `_strict_int` and the existing key constants: `input_tokens` plus both cache fields. The tokens are `None` when `usage` or `input_tokens` is missing, and the gauge skips the message; `DispatchTurns` logs one WARNING per dispatch for that, because the rotate line and the ceiling see only what the reader reads. A missing cache key adds nothing. A malformed value adds nothing and is returned as `malformed`; `DispatchTurns` logs one WARNING per dispatch for it, since the reader runs on every message. Only main-agent messages (`parent_tool_use_id is None`) are read. The CLI's API-error reply (`error` set) is not read: it is not a request, and its usage is all zeros. The measurement run counted one as a request, which set `last_tokens` to 0.
- One request arrives as several assistant messages with the same `message_id` and the same usage. Requests are counted by distinct `message_id`. A message with no `message_id` counts as its own request.
- Window: `read_context_window(await client.get_context_usage())` returns `rawMaxTokens` when it is a positive integer, else `None`. It is read once per dispatch before the query. There is no table of windows in squadron and no default.
- A window that cannot be read fails the dispatch. If the call raises, the session logs it with `logger.exception` and raises `ProviderError`; a `None` from the reader raises `ProviderError` too. The catch is `except Exception` because the SDK raises a bare `Exception` for a failed or timed-out control request. The wait is bounded by the SDK's own 60-second control-request limit.

### D4 — The dispatch is stopped by a `PostToolUse` hook, not an interrupt
Status: decided

Probed with `scripts/probes/context_ceiling.py`: a `PostToolUse` hook returning `{"continue_": False, "stopReason": ...}` ends the agent loop after that tool call. The result is `is_error=False`, `subtype="success"`, `stop_reason="tool_use"`, and the session answers the next query normally. With three parallel tool calls in one message, all three ran, the hook fired for each, and the result was the same.

`rotation_hook(gauge, cwd)` returns a hook that, for each tool call:

1. When the tool is Bash (`background_shell_guard.BASH_TOOL`), subagent calls included: reads HEAD with `read_head(cwd)` through `asyncio.to_thread`, notes whether it moved (both shas, and they differ), and stores it in `gauge.head`. A subagent's commit refreshes the stored sha, so it is never seen later as a main-thread move.
2. Returns `{}` when the input has an `agent_id`. A subagent's tool calls never stop the dispatch.
3. When `gauge.stop_requested` is set: sets `stop_cause = CEILING` and `stopped`, and returns `continue_: False`.
4. When HEAD moved in step 1 and `gauge.rotate_wanted` is set: sets `stop_cause = COMMIT` and `stopped`, and returns `continue_: False`.
5. Otherwise returns `{}`.

- HEAD is read after every main-thread Bash call, not only past the rotate line, so the sha held when the line is crossed is current and a commit made by the very next call is seen. That is one `git rev-parse` per Bash call.
- `read_head` returns `None` when git cannot say (not a repository, no commits). A `None` is never a move. The first one on a session logs one WARNING: the rotate line is skipped until HEAD can be read again, and the ceiling still applies.
- The hook reads its input with `.get` and raises nothing.
- `client.interrupt()` was rejected: it can land in the middle of a Bash command (a commit, a test run) and its result is an error result.
- Squadron identifies a stop by `gauge.stopped`, never by `stop_reason`.

### D5 — The summary uses the configured summary template, on the step's own model
Status: decided (Project Manager, 2026-11-24)

The rotation calls `capture_summary` and `seed_context` itself, not `compact()`, so the loop holds the capture's reply: its spend is counted even when the reconnect fails, and the blank check is the loop's own and changes nothing for `compact()`'s other callers.

No summary model is passed. The session is at the rotate line or the ceiling when the summary is requested; the same model reads that context from cache, and another model would pay for it uncached and may not accept it.

`rotation_instructions(params, cwd)` renders the template named by `compact.template` with `summary_render.resolve_template_instructions`, given the step's params (it loads with `load_compaction_template` and renders with `render_instructions`). `compact.instructions` is not read; nothing reads it today (#403). A user template of that name in `~/.config/squadron/compaction/` is used, as it is everywhere else. A template that cannot be found fails the step.

The step's params are the render params. A placeholder with no param (`{slice}` on a step with no slice) renders as its own text, as it does for the `summary` step today.

`ROTATION_KEEP` is then appended to the rendered text. It is appended, not passed through `{keep_section}`, because `minimal` and `item-reset` have no such slot. It tells the summarizer to also record, for the session that will continue this step:

- the task item in progress and how far it got;
- any failing test or error being worked on, what was tried, and what was ruled out;
- uncommitted changes in the working tree and what each is for;
- the next step the agent intended to take.

The template's `suffix` is not sent: it tells the reader to wait, and the fresh session must continue.

### D6 — The fresh session gets the step's prompt again, behind a rotation notice
Status: decided

The summary is the seed in the system prompt (existing framing: reference, not a task). The turn sent is a fixed notice, then the step's full resolved prompt. The notice says:

- the session was replaced to keep its context small, and the summary in the system prompt describes the work so far;
- the working tree may hold uncommitted changes, some from this step's work before the replacement and possibly some the agent did not make; inspect `git status` and `git diff` before touching anything, and leave alone what the summary and the task file do not account for;
- checked task items are done and are not to be redone; work continues from where it stopped.

An unchecked-items continuation that is rotated is followed by its rules only (`CONTINUATION_RULES`: task-checker in the foreground, no ending the turn to wait, `BLOCKED:`). They are not in the task file and must reach the fresh session. The continuation prompt itself is not resent: its count of unchecked items and its first items were read before the rotation and are stale after it. The loop takes the text to carry as `after_rotation`, and every rotation of a dispatch sends the same turn, so the turn after the sixth rotation is the same size as after the first.

Revised 20261125 after the measurement run. The first version resent the whole continuation prompt, so three of that run's four fresh sessions were told `139 unchecked item(s); first: 4.1` when sections 4 to 8 were already done. Each one read the task file and went on correctly, and one recorded the line as stale in its summary.

The hook's `stopReason` is read by the agent just before it writes the summary, so it says that the session is being replaced, that nothing is wrong, and the cause (`STOP_EXPLAINED`). In the measurement run the bare cause `commit landed past the rotate line` was summarized as "A hook then stopped continuation. Its meaning is unknown."

### D7 — Uncommitted work stays in the tree
Status: decided

Nothing is committed or stashed at a rotation. Commits follow the task file's markers; a rotation commit would break that cadence, and a stash hides work from the session that must continue it. The work is on disk and the notice (D6) points at it. What the agent held only in context is carried by the summary (D5).

### D8 — Rotations per step are bounded
Status: decided

Before this slice a stuck agent ended at the window. With rotation it would not end. Two bounds, both checked when a dispatch returns `ceiling_reached` (Data Flow step 10):

- The connection's first request was already at or over the ceiling: prompt, or seed and prompt, do not fit under it, and a rotation cannot help. The session has made one round of tool calls by then. The error names both numbers and `pipeline.context_ceiling_tokens`.
- The step has already rotated `MAX_ROTATIONS` (20) times. The first failed run would have needed about five: 977k tokens of growth, with each session running from its start to the first commit past 200k.

Both raise `ContextCeilingError`, which `_provider_failure` stamps as `FailureKind.CONTEXT_CEILING`.

A rerun after either failure, or after a run killed during a rotation, gets the plain step prompt and finds the step's uncommitted work in the tree with no notice about it. That is what a rerun after any failed implement step gets today. Changing it is [#399](https://github.com/ecorkran/squadron/issues/399).

### D9 — Configuration
Status: decided

| Key | Type | Default | Read with |
|---|---|---|---|
| `pipeline.context_rotate_tokens` | int | 200000 | `get_positive_int_config` |
| `pipeline.context_ceiling_tokens` | int | 500000 | `get_positive_int_config` |
| `pipeline.context_warn_share` | float | 0.8 | `get_open_unit_interval_config` |

- Both lines are absolute because the context an agent needs to work is a fixed size, not a fraction of the window. Neither default is a measured optimum. 200,000 is one fifth of the window the CLI reports and 500,000 is half of it. A step that commits as often as the first failed run did (about every 90k tokens) rotates long before the ceiling. The measurement in Success Criteria may change either number; that is a one-line default change.
- A rotate line above the ceiling is a configuration error and fails the dispatch (Data Flow step 1). Setting the two equal turns the rotate line off: the ceiling fires first.
- The warn line is relative because it is about the window. With the defaults it sits above the ceiling, so in normal operation it never fires: it is the alarm that the ceiling did not hold.
- There is no off switch. A ceiling above the window is the same thing.

### D10 — A fresh connection gets what is left of the run's budget
Status: decided

`open_pipeline_session` puts the run's remaining cost cap in `base_options.max_budget_usd`, and `_reconnect` builds every fresh client from `base_options`. The CLI's cost total is per connection (`SessionCostMeter` is replaced on reconnect for that reason), so today each rotated session is granted the same budget again. A step that rotates five times could spend the cap five times.

`_reconnect`, when a budget is set, works out the remainder first: the current `max_budget_usd` less the connection's total (`cost_meter.last_total`).

- A remainder of zero or less raises `BudgetExhaustedError` before the old client is disconnected. The session keeps its working client and is not marked unusable.
- Otherwise the old client is disconnected and `base_options` is replaced with `dataclasses.replace(self.base_options, max_budget_usd=remainder)`. The options object is never mutated, as `_seeded_options` already promises.

This applies to every rotation, the `compact` action's included. The `compact` action stamps a `BudgetExhaustedError` with `cost_cap_stamp`, so the executor ends the run on it as it does for a dispatch. Any provider error that leaves `compact()` after the capture, a failed model restore included, carries the capture's spend, and the `compact` action records it.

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

`_provider_failure` has two other callers and takes no report.

```json
{
  "window_tokens": 1000000,
  "rotate_tokens": 200000,
  "ceiling_tokens": 500000,
  "warn_tokens": 800000,
  "requests": 497,
  "peak_tokens": 262340,
  "mean_tokens": 148210,
  "last_tokens": 61240,
  "rotations": 5,
  "ceiling_rotations": 0
}
```

- `requests` counts main-agent requests by distinct `message_id`, summary captures included.
- `mean_tokens` is the gauge's own sum of those requests' context divided by `requests`. It is not derived from the step's recorded prompt tokens, which come from result messages and may include subagent requests.
- `ceiling_rotations` counts the rotations the ceiling forced, the pre-check's included. The rest happened at a commit.

### Log lines

- WARNING, once per connection: `dispatch: context {n} tokens is past {share} of the {window}-token window`. A step that rotates can log it once in each connection.
- INFO, per rotation at a commit: `dispatch: context {n} tokens is past the rotate line ({rotate}) and a commit landed; rotating the session (rotation {k})`.
- WARNING, per rotation at the ceiling: `dispatch: context {n} tokens reached the ceiling ({ceiling}) with no commit since the rotate line; rotating the session (rotation {k})`.
- WARNING, once per session: HEAD cannot be read in `{cwd}`; the rotate line is skipped until it can be read again.
- WARNING, once per dispatch: an SDK message has no readable input token count; the context ceiling cannot see this request.

## Integration Points

### Provides to Other Slices

- Nothing. No other slice reads the `context` block yet.

### Consumes from Other Slices

- 158 and 932 as listed.

## Success Criteria

### Functional Requirements

- [x] Every result of `_dispatch_via_session` after the model switch carries the `context` block with the fields above.
- [x] A connection whose context passes `warn_share × window` logs one WARNING naming the context and the window, and no second one on that connection.
- [x] A dispatch whose context is past the rotate line stops at the first main-thread Bash call that moves HEAD, rotates, and continues; the step succeeds, `rotations` is at least 1 and `ceiling_rotations` is 0.
- [x] A commit made before the rotate line is passed does not rotate the session.
- [x] A dispatch whose context reaches the ceiling stops at the next main-thread tool call, rotates, and continues; `ceiling_rotations` is at least 1 and the rotation is logged at WARNING.
- [x] In a directory where HEAD cannot be read, one WARNING is logged, the rotate line never fires, and the ceiling still rotates.
- [x] A rotate line above the ceiling fails the dispatch with an error naming both keys.
- [x] A subagent's tool calls and usage neither stop the dispatch nor count toward the gauge.
- [x] A dispatch that starts on a session already over the ceiling rotates before sending its prompt, the fresh session's seed is the captured summary, and `requests` counts no request twice.
- [x] The summary instructions are the configured template rendered with the step's params, followed by `ROTATION_KEEP`. A user template of the configured name is used.
- [x] The summary capture is not stopped by the hook and not short-circuited by the pre-check. A blank summary fails the step with `FailureKind.CONTEXT_CEILING` and seeds nothing.
- [x] The summary's text is not in the step's `response`. A JSON-reply step that rotates still yields its JSON object.
- [x] A stop with a background agent running waits for the agent as any dispatch does, then rotates; the step's background counters cover every dispatch of the step.
- [x] An implement step that rotates during an unchecked-items continuation sends the continuation's rules to the fresh session, without its count of unchecked items or its first items, and still ends with every item checked. After several rotations the turn sent carries the step prompt once.
- [x] A connection over the ceiling at its first request, and a step past `MAX_ROTATIONS`, each fail with `FailureKind.CONTEXT_CEILING` and a message naming the config key.
- [x] A window that cannot be read fails the dispatch with a provider error naming the window read.
- [x] A reconnect that fails during a rotation fails the step with a provider failure that carries the `context` block and the spend so far, the summary capture's included.
- [x] After a rotation the fresh client's `max_budget_usd` is the previous one less what the replaced connection spent. At zero or less the step fails with `FailureKind.COST_CAP` and the session still has its connected client. The `compact` action's failure carries the same failure kind.
- [x] The step's recorded usage includes the summary captures.
- [x] Measured on one long implement step (amoeba, where the failures occurred): requests, peak and mean context per request, rotations, ceiling rotations, the context at each rotation, cost, and cost per checked task item, set beside the same figures for `run-20261123-p6-ca3ac353`. The step finishes. Results are posted on issue #394.
  - Baseline, counted from the session transcript the way the gauge counts: 497 distinct main-agent message ids (the synthetic error message excluded), context as the same three-field sum, peak 976,721, mean 541,092; $35.23; 170 items. That run had no summary captures and no subagent requests in its transcript.
  - Read with the result: how many rotations the ceiling forced, and for each rotation whether the fresh session redid work the summary should have carried. This is the only evidence of how well a step continues after a rotation, and it decides the two defaults.
  - Result, 20261125: run `run-20261125-p6-fbf201a3`, amoeba slice 263, `sonnet`, default config. Posted at https://github.com/ecorkran/squadron/issues/394#issuecomment-7163865240.

    | | Slice 263, with the ceiling | Slice 261, baseline |
    |---|---|---|
    | Outcome | all 207 items checked | failed at 170 of 312 items |
    | Requests | 578 | 497 |
    | Peak context per request | 354,232 | 976,721 |
    | Mean context per request | 171,407 | 541,092 |
    | Rotations | 4 | 0 |
    | Rotations forced by the ceiling | 0 | n/a |
    | Context at each rotation | 231,439; 314,366; 247,705; 353,597 | n/a |
    | Cost | $19.19 | $35.23 |
    | Cost per checked item | $0.093 | $0.207 |

    The baseline ran `sonnet-high` on a different slice, so the cost columns are indicative. No redone work was found in the five session transcripts: each fresh session started at about 35,000 tokens and made its first edit 11,000 to 38,000 tokens later, and the nine commits are one per marker. The ceiling forced no rotation, so the run is no evidence about a mid-task rotation, and the two defaults are unchanged. The step's record ends `failed` because the Claude login expired after the last commit, with every item checked; the resumed run found nothing left to implement and completed. The run showed two defects, fixed in a27a1eef (see D6). Its `context` block reads 579 requests and a mean of 171,111 because it counted the login failure's error reply as a request of 0 tokens; the table gives the figures without it, recounted from the transcripts. That is fixed with the code review's findings.

### Technical Requirements

- [x] Unit tests for `ContextGauge` (duplicate message ids, no message id, skipped message, warn once per connection, rotate line, ceiling, `first_tokens`, mean, `reset_connection` keeps the counters), `ContextReport.absorb` (twice adds nothing), `read_context_tokens` and `read_context_window`.
- [x] Unit tests for the hook, called directly with a hook input: a subagent call; the ceiling flag; a Bash call that moves HEAD with and without `rotate_wanted`; a Bash call that does not move HEAD; a tool that is not Bash; an unreadable HEAD (one WARNING, no stop).
- [x] Unit tests for `dispatch_within_ceiling`: no rotation, several rotations, both bounds, blank summary, a rotated continuation followed by its rules and not its prompt, summary text absent from the combined reply, telemetry and background counters combined, capture failure still counted, reconnect failure becomes `ProviderError` with the capture's spend.
- [x] Unit tests for `rotation_instructions`: the configured template, a template with no `{keep_section}` slot, a missing template, and `ROTATION_KEEP` present in each.
- [x] The fake clients gain `get_context_usage` returning `rawMaxTokens`: `ScriptedClient` in `tests/pipeline/conftest.py` and `_make_client` in `tests/pipeline/test_sdk_session.py`.
- [x] Every direct `SDKExecutionSession(...)` construction in tests passes a gauge (`tests/pipeline/test_sdk_session.py`, `tests/pipeline/conftest.py`).
- [x] Every `AsyncMock(spec=SDKExecutionSession)` double that is dispatched through sets `context_gauge` to a real `ContextGauge`: `tests/pipeline/actions/test_dispatch_session.py`, `tests/pipeline/actions/test_dispatch_usage.py`, `tests/pipeline/test_sdk_integration.py`, `tests/pipeline/test_sdk_budget.py`, `tests/pipeline/test_sdk_wiring.py`.
- [x] Session tests: a stream whose usage crosses the ceiling sets the flag and, after the hook stops it, returns `ceiling_reached`; `capture_summary` on a session over the ceiling sends its query; a stop with a background agent in the ledger; a window read that raises fails the dispatch; a rotate line above the ceiling fails the dispatch.
- [x] `tests/pipeline/test_sdk_budget.py`: the reconnect budget (D10), including the exhausted case leaving the client connected.
- [x] A test that the session from `open_pipeline_session` and its installed `PostToolUse` hook share one gauge.
- [x] `tests/pipeline/test_background_shell_guard.py`: the two `pipeline_hooks()` calls pass a hook, and the equality assertion on `options.hooks` becomes a comparison of event names and matchers, since the hook is a new closure on each call.
- [x] `tests/pipeline/test_implement_progress.py`: the `continue_until_finished(session, ...)` calls pass a dispatch callable.
- [x] A test that replay classification maps `FailureKind.CONTEXT_CEILING`.
- [x] Usage fixtures use the keys `scripts/probes/context_ceiling.py` prints.
- [x] `ruff format`, `ruff check`, `pyright` clean. CHANGELOG bullet.

### Integration Requirements

- [ ] `P6`, `P56` and `P456` run unchanged with no config set.
  - 20261125: the slice changed no pipeline definition, the three keys have defaults, and all three pass `sq run --validate --strict`. `P6` ran live at the defaults through every step (`run-20261125-p6-fbf201a3`). `P56` and `P456` were not run live.
- [x] `sq config list` shows the three keys.

### Verification Walkthrough

The SDK facts D3 and D4 rest on can be re-run at any time:

```bash
.venv/bin/python scripts/probes/context_ceiling.py serial --model claude-haiku-5-5
.venv/bin/python scripts/probes/context_ceiling.py parallel --model claude-haiku-5-5
```

Each prints the window before any query, the usage and `message_id` of every assistant message, the hook calls, the stopped result (`is_error: false`, `subtype: success`) and a follow-up turn on the same session. Run again on 20261124 with the SDK at 0.2.179: `rawMaxTokens` 1000000 before any query; `serial` stopped after the first of three Bash calls with `stop_reason: tool_use` and the follow-up said only `one` had run; `parallel` ran all three calls, the hook fired three times, and the result had `stop_reason: end_turn`, not `tool_use`, so `stop_reason` is not a reliable mark of a stop and squadron never reads it (D4).

After implementation, run live on 20261124 in a scratch project (`~/source/repos/manta/temp/scratch-951`), with `haiku` for every model. The commands below use the repo's own `.venv/bin/sq`, written `sq`, because an installed tool does not have this slice until it is released.

1. Check the SDK: from the repo, `uv sync`, then `uv pip show claude-agent-sdk` shows 0.2.179 or later. Observed: 0.2.179.
2. Build the scratch project once. `git init`; `cf init --lite --name scratch-951`; copy the AI project guide into `project-documents/ai-project-guide` (the pipeline fails without it: `Run 'cf guides update' to restore the guide`); write `100-arch.scratch.md`, `100-slices.scratch.md`, `108-slice.scratch-greeter.md` and a task file `108-tasks.scratch-greeter.md` with four tasks that each create one tiny module and end in a `**Commit**:` marker. Then `cf set arch 100-arch.scratch`, `cf set slice 108-slice.scratch-greeter`, `cf set phase "Phase 6: Implementation"` and `cf config set workflow.review_enabled false`, and commit everything on `main`. Keys are set with `--project` so they live in the scratch project's `.squadron.toml`, not the user config.
3. Rotate at a commit. The first request of a step is 21,000 to 26,000 tokens, and four tiny tasks do not grow past 60,000, so the rotate line is 30000 here:
   ```bash
   sq config set pipeline.context_rotate_tokens 30000 --project
   sq run P6 108 -m haiku -p summary-model=haiku,review-model=haiku -v --run-id run-951-walk-commit
   ```
   Observed in the log, four times:
   ```
   dispatch: context 41686 tokens is past the rotate line (30000) and a commit landed; rotating the session (rotation 1)
   seeded fresh session via system prompt (3806 chars, source: compact)
   ```
   (later rotations: 32208, 30912 and 31927 tokens; seeds of 952, 4251 and 4140 characters). The slice branch holds `feat: add hello`, `feat: add goodbye`, `feat: add shout` and `feat: add whisper`, one commit per task, all five task items checked and nothing redone. The run then paused at `implement-1` with `agent ended on a question`: the agent asked about adding a walkthrough, which the scratch slice has none of. That is the scratch project, not the rotation.
4. Read the record:
   ```bash
   jq '.completed_steps[].action_results[] | select(.action_type=="dispatch") | .metadata.context' \
     ~/.config/squadron/runs/run-951-walk-commit.json
   ```
   Observed: `requests: 34`, `peak_tokens: 43070`, `mean_tokens: 31996`, `last_tokens: 29147`, `rotations: 4`, `ceiling_rotations: 0`.
5. Rotate at the ceiling. Reset the scratch project to `main` before the slice (delete the slice branch), set both lines to the same value and run again with a new run id:
   ```bash
   sq config set pipeline.context_ceiling_tokens 30000 --project
   sq run P6 108 -m haiku -p summary-model=haiku,review-model=haiku -v --run-id run-951-walk-ceiling
   ```
   Observed, five times for `implement-1`:
   ```
   dispatch: context 32500 tokens reached the ceiling (30000) with no commit since the rotate line; rotating the session (rotation 1)
   seeded fresh session via system prompt (1476 chars, source: compact)
   ```
   (the five seeds were 1476, 3425, 1932, 118 and 2301 characters). `implement-1` recorded `requests: 45`, `peak_tokens: 38738`, `rotations: 5`, `ceiling_rotations: 5`. Every later dispatch step rotated as well and recorded the same equality: `close-out` 1 and 1, `revise-code` 6 and 6. The pipeline completed through the merge.
6. Failure bound. Reset the scratch project again, set both keys to 5000 and run with a new run id. The first request was 26,151 tokens, so the dispatch stopped at its first tool call. Observed:
   ```
   dispatch: step implement-1 failed: the session's first request already carried 26151 tokens, at or over pipeline.context_ceiling_tokens (5000); rotating cannot make the prompt fit under it
   ```
   and in the run record `failure_kind: context_ceiling` and `rotations: 0`. Afterwards: `sq config unset pipeline.context_rotate_tokens --project` and `sq config unset pipeline.context_ceiling_tokens --project`; `sq config list` shows 200000, 500000 and 0.8 again.
7. Measurement: run the implement step of one long amoeba slice at the defaults, extract the `context` block and `usage` as in step 4, and post the before/after table on issue #394 (Task 28).

Caveat from steps 3 and 5: the summaries seeded at a rotation varied from 118 to 4,724 characters for the same kind of stop. How much of what a step needs a 118-character summary carries is what the measurement run has to read.

## Risk Assessment

### Technical Risks

- A rotation at the ceiling loses what the agent held only in context: a half-formed plan, a test failure it was about to act on. A rotation at a commit loses much less, but the summary is still the only carrier of anything not on disk.
- How well a step continues after a rotation is not measured. The probes cover the mechanics only.

### Mitigation Strategies

- The rotate line moves rotations to commits, and `ceiling_rotations` and the WARNING show every time the ceiling had to act instead.
- The stop is at a tool boundary, the tree is untouched, the summary is told to record in-progress state (D5), and the notice sends the agent to `git status` and the task file first.
- The low-line runs in the walkthrough exercise both kinds of rotation several times on real work before the long run, and the measurement run is read for redone work before the defaults are kept.

## Implementation Notes

### Development Approach

1. `read_context_tokens` and `read_context_window` in `providers/sdk/usage.py`; `context_ceiling.py` (limits, gauge, hook, report); config keys; SDK floor and lock. Tests.
2. Session wiring: the required gauge, `DispatchTurns`, HEAD and window reads, hook, `enforce_ceiling`, `ceiling_reached`, the reconnect budget; fake clients, session doubles and the existing test files.
3. `context_rotation.py` with tests; `continue_until_finished` and `_finish_implementation` take the dispatch callable.
4. `_dispatch_via_session` integration, `stamp_context`, `FailureKind.CONTEXT_CEILING`, replay classification, the `compact` action's cost-cap stamp.
5. Low-line live runs, then the long measurement run.

### Special Considerations

- `get_context_usage()` is a control request on the event loop; it is awaited once per dispatch, before the query, never from inside the hook.
- The hook runs for every tool call of every pipeline dispatch. For a tool that is not Bash it reads two fields and returns. For Bash it also runs one `git rev-parse` in a thread.
- The window the CLI reports is taken as given. The probe saw 1,000,000 for both `claude-sonnet-5-5` and `claude-haiku-5-5`.
