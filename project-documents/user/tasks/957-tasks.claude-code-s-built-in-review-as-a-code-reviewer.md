---
docType: tasks
slice: claude-code-s-built-in-review-as-a-code-reviewer
project: squadron
lld: user/slices/957-slice.claude-code-s-built-in-review-as-a-code-reviewer.md
dependencies:
- 434-recipe-reviews-in-pipelines
- 435-repeated-reviewers-and-finding-dedupe
- 953-a-verifier-decides-which-code-findings-gate
- 954-later-review-rounds-look-only-at-what-changed
- 955-review-precision-from-what-happened-to-each-finding
projectState: 0.26.2 released; slice 957 implemented on its branch, awaiting code review
dateCreated: 20261223
dateUpdated: 20261224
status: complete
turns: 75
promptTokens: 7346126
cachedTokens: 6910167
cacheWriteTokens: 435901
completionTokens: 78040
durationSeconds: 639.4
costUsd: 6.43067
usageRounds: 2
pricedRounds: 2
usageByModel:
  claude-opus-5-6:
    rounds: 2
    costUsd: 6.430670599999999
    completionTokens: 78040
revision_number: 1
---

# Tasks: Claude Code's Built-In Review as a Code Reviewer

## Context Summary

- A recipe reviewer can name `command: code-review`. Squadron then runs Claude Code's `/code-review` through the SDK provider on the resolved diff range, reads the structured answer from the message stream and turns it into a `ReviewResult`. Merge, round rules, records and the revise loop stay as they are.
- The slice design (`lld` above) governs; a task that implements a decision cites it (D1–D10). Read that part first.
- Order: request, answer and provider options (1–3), recorded streams (4), agent (5–6), shared pieces moved without a change in behavior (7), the command review (8–9), the recipe option and its refusals (10–12), the shipped recipe (13–14), live checks and docs (15–16), validation (17).
- No shipped recipe uses the command until Task 14. No default changes at all: the recipe is chosen by name (D10, Project Manager, 20261224).
- `sdk/agent.py`, `review_client.py` and `parsers.py` are over the file-size guideline: put logic in the new modules and only calls there.
- **Decided here, with the design updated to match:**
  - Also refused (D2): an alias with `tool_use = false`, and `--rules-dir`. A step's `allowed_tools` list does not reach the command; one WARNING says so.
  - `StructuredOutput` is not counted as a tool call; tokens come from the difference of `model_usage`, a running total per connection; turns are the subagent's distinct message ids (D3).
  - The "no tool call succeeded" check counts the calls of the attempt that answered. An error on the second attempt still carries the first one's cost (D4).
  - Backticks in added text become single quotes (D6).
  - `rulesSource` is `none` when a recipe sends no rules, beside the empty `projectRules` (D6).
- **Existing tests:** mechanical updates (a moved name, a changed signature, a pinned set, count or text, a patch target) are made in the task that makes the change. A test changes what it asserts only where a named design decision reverses the behavior it pins; note each such test under the task. Tests named below are examples, not the whole list.
- **Every task** ends with `ruff format`, `ruff check`, `pyright` (zero errors) and the touched area's tests passing. Markers sit at the working points between groups of tasks.
- Next: whatever the maintenance plan names after entry 50. Slice 956 can use the recipe.

## Task 1 — The command line (`review/command_review/request.py`)

- [x] **1.1 Create the pure module** (D5, D6). It runs no git and reads no file
  - [x] The command name `code-review`, the flags `--max-findings all --include-nits --include-pre-existing`, and the fixed sentences are each defined once, here
  - [x] A function builds one line from effort, range, exclusions, earlier findings and ruling: `/code-review <effort> <flags> <range> -- . <exclusions> <added text>`, each exclusion as `:!<pattern>`
  - [x] The effort is an `Effort`; `None` and `Effort.none` raise `ValueError`
  - [x] Added text appears in a later round or with a ruling, in D6's order, and ends with D6's fixed last sentence. An `earlier_findings` input makes it a later round, and a later round always gets the instruction to report only defects in this diff's lines. Its findings are split on newlines and numbered, not parsed; the `(none)` that `render_earlier_findings` gives for an empty list adds no findings
  - [x] In added text all whitespace runs become one space, a zero-width space goes between every two adjacent dashes, and a backtick becomes a single quote
- [x] **1.2 The exclusion list**
  - [x] A function takes the template's `diff_exclude_patterns` and returns it without `*.yaml`, `*.yml`, `*.toml` and `*.json` (one constant), plus `DOCS_ROOT` when the caller says to exclude it
- [x] **1.3 Tests** in `tests/review/command_review/test_request.py` (new package with `__init__.py`)
  - [x] First round (no added text), later round, later round with `(none)` (the instruction and no findings), ruling only, and both; the result has no newline
  - [x] An earlier finding titled `` `--fix` is ignored ``: the text contains no `--fix` and no backtick; `---` has no two adjacent dashes left
  - [x] The flags come before the range, and nothing after the range contains `--` except the pathspec separator
  - [x] `*.md` stays excluded and `*.yaml` does not; the docs root is there only when asked for
  - [x] Effort: 2

## Task 2 — The answer's models and mapping (`review/command_review/answer.py`)

- [x] **2.1 Pydantic models and schema** (D3)
  - [x] Models for the answer and one finding with D3's fields, all required, extra fields forbidden; `summary` has at least one character; `category` is `ReviewCategory`
  - [x] The JSON schema is generated from the models. `diff_read` carries D3's description
- [x] **2.2 Mapping to `ReviewFinding`**
  - [x] One severity table: `important` and `pre_existing` to CONCERN, `nit` to NOTE
  - [x] Title: the summary's first sentence without a leading `[severity]` tag. Description: the whole summary, a blank line, the failure scenario
  - [x] Location: `file:line`, or `file` when `line` is null or below 1. An absolute path inside the checkout becomes relative, comparing resolved paths (macOS `/tmp` is `/private/tmp`); a leading `./` is dropped; an empty file gives `UNVERIFIED_LOCATION`
- [x] **2.3 What squadron adds, as one hash** (D8)
  - [x] A function returns a sha256 over the schema, the flags and the fixed sentences. Both modules' constants feed it
- [x] **2.4 Tests** in `tests/review/command_review/test_answer.py`
  - [x] Each severity; each location case above; a tagged and an untagged summary; a one-sentence and a longer one
  - [x] An unknown severity, a missing field and an extra field each fail validation
  - [x] The schema's category values equal `ReviewCategory`'s, and the hash changes when a flag or a schema field does
  - [x] Effort: 2

## Task 3 — Provider options and the one config builder

- [x] **3.1 New fields and names**
  - [x] `AgentConfig.command_output_schema: dict | None = None` and `AgentConfig.unapproved_tools: list[str]`, empty by default, each with a comment (D3, D7)
  - [x] `providers/base.py`: metadata keys for the command's answer and the CLI version
  - [x] `providers/errors.py`: `ReviewNotPerformedError(ProviderError)`
- [x] **3.2 `ClaudeSDKProvider.create_agent`**
  - [x] SDK `tools` is `allowed_tools` plus `unapproved_tools`, translated; SDK `allowed_tools` is `allowed_tools` alone; `tools_given` lists both. The #69 comment says when they differ
  - [x] With a schema, `output_format` is `{"type": "json_schema", "schema": ...}`
- [x] **3.3 `command_agent_config` in `review/command_review/config.py`** (D7), the only place these options are written. Tasks 4, 8 and 15 call it
  - [x] Its inputs are the review's `cwd` (in `sq review pr` the pull request's worktree), the provider profile, the model, the alias's `tool_use` as `model_allows_tools`, the effort and the output budget. Credentials are `profile_credentials(profile)` and the mode
  - [x] `allowed_tools` is `[read_file, grep, list_files]`, passed through `resolve_effective_tools` with `suppressed=False`; `unapproved_tools` is `[bash]`. An emptied list raises, since Task 11 refuses such an alias earlier
  - [x] `permission_mode` is `dontAsk`; `claude_settings` is `json.dumps` of D7's object; setting sources are empty; auto-memory is off; the system prompt is the default one, as in the trial; the schema is Task 2's
  - [x] The mode is `client`, as for every review. There a throttle goes on reading the same command's stream, so an answer or tool call is never left over from another run of the command
- [x] **3.4 Site guards.** The new `AgentConfig` call is registered in `tests/tools/test_effective_tools.py`, and `tests/providers/test_effort_inventory.py`. `tests/providers/agent_config_sites.py` drives a whole call, so its entry waits for Task 8
- [x] **3.5 Tests** in `tests/providers/sdk/test_provider.py` and `tests/review/command_review/test_config.py`
  - [x] With both new fields unset, the options are what they were, and `tools` equals `allowed_tools`
  - [x] The builder's config through the provider: Read, Grep, Glob and Bash in `tools`; Bash not in `allowed_tools`; the schema in `output_format`; `settings` parses to D7's object; `dontAsk`; the effort; `cwd` is the given one
  - [x] Effort: 2

**Commit**: `feat: add the code-review request, answer schema and SDK options`

## Task 4 — Recorded message streams

- [x] **4.1 A recorder** `tests/providers/sdk/fixtures/record_command_streams.py`
  - [x] It runs Task 1's line with the options `ClaudeSDKProvider` makes from `command_agent_config`, with a wrapper around the SDK's transport that writes every raw message as one JSON line. It is a script, never collected by pytest
  - [x] It uses a scratch git repository it creates in a temporary directory, and claude-sonnet-5-6
  - [x] It writes the recorded Claude Code version once, to `command_stream_version.json`
- [x] **4.2 Record five streams** as `command_<name>.jsonl`: a good answer with at least one finding; `diff_read: false` (a range that does not exist); no structured answer; a top-level answer (a command name that does not exist, so the session's model answers); a login failure (an empty `CLAUDE_CONFIG_DIR`, with `ANTHROPIC_API_KEY` and `CLAUDE_CODE_OAUTH_TOKEN` unset, as in walkthrough step 3; the stream must contain the login message)
  - [x] Confirm the CLI accepts the generated schema, including its `$defs`

  Done: four streams are live; the CLI accepted `$defs`. `no_answer` is edited from the good one, because no live run could be made to miss its answer. The `diff_read: false` file is `command_diff_not_read.jsonl`.

  Try each one live first. When a stream cannot be produced live, build it from the good one by removing or editing the `StructuredOutput` call and its result, and say so in the README. When the CLI refuses `$defs`, inline them in Task 2's schema function.
- [x] **4.3 Sanitize**
  - [x] Paths, session, message and task ids, account and rate-limit values are placeholders, one distinct placeholder for each distinct id, so the number of distinct message ids stays what it was; the `init` message keeps only its type, subtype, session id, model and `claude_code_version`
  - [x] A search of the files for the home directory, the user name and the email finds nothing
- [x] **4.4 A loader** in `tests/providers/sdk/command_streams.py` that parses a file with the SDK's own message parser and returns the messages
- [x] **4.5 `fixtures/README.md`** gains a section: how to record, the version, what was edited
- [x] **4.6 The version test** (D8), `tests/providers/sdk/test_command_stream_version.py`
  - [x] It compares the installed SDK's `_cli_version.__cli_version__` with the recorded version. Its failure message says to record the streams again and to repeat the live checks
  - [x] Effort: 3

**Commit**: `test: record code-review message streams`

## Task 5 — Readers of a command's answer

- [x] **5.1 `providers/sdk/command_answer.py`** (new)
  - [x] The tool name `StructuredOutput` is defined once, here
  - [x] It keeps the last `StructuredOutput` input from a message with `parent_tool_use_id` set, and forgets it when that call's result is an error. A top-level call is never kept
  - [x] It keeps the subagent's model ids (not `<synthetic>`), its distinct message ids for the turn count, and `claude_code_version` from the `init` message
- [x] **5.2 `usage.py`: tokens of a command run**
  - [x] A function sums `inputTokens`, `outputTokens`, `cacheReadInputTokens` and `cacheCreationInputTokens` over the models in `model_usage`, read as defensively as `read_result_usage`
  - [x] A per-connection meter returns the difference since the last result, reset like `SessionCostMeter`. The module docstring, which says `model_usage` is never read, is corrected
- [x] **5.3 `review/turn_capture.py`**: `TurnCapture` gains the command's answer, the CLI version and the text of the last result message, which `collect_turn` otherwise skips as a duplicate. All default to `None`; the prose parts do not change
- [x] **5.4 Tests** in `tests/providers/sdk/test_command_answer.py`, which feed Task 4's streams and edited copies of them to the reader, and in `test_usage.py` and `tests/review/test_turn_capture.py`
  - [x] Good stream: answer, model, version and message ids. The top-level, no-answer and login streams: no answer
  - [x] A subagent answer followed by a top-level one: the subagent's. Two subagent answers, the first with an error result: the second
  - [x] Two running totals: the second reports only its own tokens
  - [x] Each new `TurnCapture` field is read when stamped; an ordinary SDK review's `raw_output` is as before
  - [x] Effort: 2

## Task 6 — The agent reads a command run

- [x] **6.1 `agent.py` and `api_error.py`**. A command run is one whose options have an `output_format`, which only a `command_output_schema` sets
  - [x] The reader of 5.1 is reset at the start of each `handle_message`, like the agent's own counters; the meter of 5.2 is created and replaced beside `SessionCostMeter`
  - [x] In a command run: `StructuredOutput` calls and their results are left out of the tool counts and the tool record; answering models, turns and tokens come from 5.1 and 5.2; the final message's metadata carries the answer and the CLI version
  - [x] In a command run `api_error_from_reply` also returns an error for a subagent's message; in every other run it still returns `None` for one
- [x] **6.2 Tests** in `tests/providers/sdk/test_agent_command_run.py`, with a client that replays Task 4's streams
  - [x] Good stream: the final message has the answer, version, tokens and turns above 0, and no `StructuredOutput` in the counts or the record
  - [x] A subagent message with a typed API error raises that error
  - [x] Two results on one connection: the second reports only its own tokens and cost, and still the CLI version, which only the connection's first `init` message may carry
  - [x] A rejected rate-limit event goes through the existing backoff without a second query, before the answer and after it, and the answer is stamped once. When the retries run out the error is the plain `ProviderError` that client mode raises for every review
  - [x] The stream ends after the answer with no result message: no answer is stamped
  - [x] The existing `test_agent.py` and `test_api_error_reply.py` pass unedited
  - [x] Effort: 2

**Commit**: `feat(sdk): read a command's structured answer from its subagent`

## Task 7 — Move the shared pieces, with no change in behavior

- [x] **7.1 `review/cited_paths.py`**
  - [x] `_check_cited_paths` becomes `check_cited_paths`, with `_resolve_under`, `_count_lines` and their constants
  - [x] It needs `location_path`, `location_span`, `location_line` and `UNVERIFIED_LOCATION`, which `parsers.py` defines and also uses. Move those and their patterns too, and have `parsers.py` import them, so there is no import cycle
  - [x] Every module in `src/` and `tests/` that imports a moved name from `parsers` imports it from `cited_paths` (for example `rounds/gating_scope.py`, `addressed/screens.py`, `metrology/audit_parse.py`)
- [x] **7.2 Its tests**: `tests/review/test_parsers.py` and the other tests that use a moved name change only their imports, the patch target of `_MAX_LINE_CHECK_BYTES`, and their log filters
  - [x] The moved warnings now log as `squadron.review.cited_paths`. Every test that captures or filters on `squadron.review.parsers` and looks for "does not exist on disk" or a line-count message also reads the new logger, the ones that assert no warning included, or those would pass without checking anything
- [x] **7.3 `review/agent_call.py`** (D4), moved out of `run_review_with_profile`
  - [x] Create the agent, read the deadline, run the caller's turns on a `TurnCapture`, shut down, time and price the call; on a `ProviderError` set its duration, cost and basis and re-raise it
  - [x] Stamping duration, turns, usage, cost, tool telemetry and answering models on the result, and the two WARNINGs about a substituted model and several models, move too, so the command review does not copy them
  - [x] `_collect_review` and prompt building stay in `review_client.py`; the provider is still looked up there and passed in. So do the fields that come from prompt building (`injected_files`, `diff_injection`, `conventions_source`) and the coverage check, which must still run after the tool counts are stamped
- [x] **7.4 Its tests**
  - [x] `tests/review/test_review_client.py` passes with only patch targets changed (`TestRunCost` patches the module's `time`)
  - [x] `tests/review/test_agent_call.py` (new): the agent is shut down after success, after a `ProviderError` and after a cancellation
  - [x] Effort: 3

**Commit**: `refactor(review): extract the cited-path check and the call lifecycle`

## Task 8 — `run_command_review`: the call and the result (`review/command_review/run.py`)

- [x] **8.1 The call**
  - [x] The signature equals `run_review_with_profile`'s. `rules_content` is not sent (D6); a given `allowed_tools` is not applied and logs one WARNING
  - [x] Off the event loop: it computes the exclusions, checking with `changed_paths` that something is left; when only files under the docs root are left, the docs root is not excluded (D5). An empty list raises `EmptyDiffError`; `None`, which means git failed, raises `EmptyScopeError` with the case `UNCOMPUTABLE`, as `resolve_round` does
  - [x] It sends Task 1's line on the config of Task 3's builder, through `agent_call.py`. The line is logged at DEBUG, the number of failed or refused tool calls at INFO

  Changed by Task 14: the range check is now the shared `assert_reviewable_scope`, so an empty range raises `EmptyScopeError` with the case `NO_CHANGES` in place of `EmptyDiffError`. `test_run.py` checks both cases, with no call made.

- [x] **8.2 The result**
  - [x] Findings from Task 2, then `check_cited_paths`; verdict `verdict_from_findings`, source DERIVED; `raw_output` is the answer as JSON; `categories_normalized` is true; `injected_files` is empty; requested and answering model, profile, effort and settings sources are set
  - [x] `ReviewResult` gains one optional field, a small frozen dataclass with the command, the effort and the CLI version. It is not in `to_dict()`
- [x] **8.3 Tests** in `tests/review/command_review/test_run.py`, with a real git repository and a scripted SDK client that replays streams
  - [x] The signature equals `run_review_with_profile`'s
  - [x] `run_command_review` is registered in `tests/providers/agent_config_sites.py`, with the settings-policy and credentials tests that use it
  - [x] Good stream: findings with `location_verified` set, model, version, cost
  - [x] `diff_read: true`, no findings, tools used: PASS
  - [x] A diff of `.py` and `.yaml` files: `.yaml` is not excluded. Only files under the docs root reviewable: the docs root is not excluded; with others it is
  - [x] An empty range and a range git cannot read give the two different errors, with no call
  - [x] Effort: 3

## Task 9 — `run_command_review`: attempts and failures

- [x] **9.1 Attempts** (D4)
  - [x] Both attempts and all four checks of 9.2 run inside the turns that `agent_call.py` awaits, so an error from any of them leaves through its `ProviderError` branch, which sets duration, cost and basis
  - [x] Before each attempt the capture's answer and last-result text are cleared. After it, when no result message was seen (a result message with an empty text counts as seen), the stream ended early: `ReviewNotPerformedError` at once
  - [x] A result message with no answer is followed by the same line once more on the same agent. Nothing else is tried again
- [x] **9.2 `ReviewNotPerformedError`** for each of D4's four conditions. The message names the condition, then the CLI's own reply, shortened
  - [x] `TurnCapture` sums tool calls over both attempts, so the tool check takes the successful calls after the attempt that answered minus those before it
- [x] **9.3 What a failure cost**
  - [x] A `ProviderError` that leaves the attempts gets the capture's telemetry and tool-call count added to its own, or in place of none; with an empty capture it stays as it is. This is in `run.py`, before the error reaches `agent_call.py`, which prices the sum; errors of ordinary reviews do not change
- [x] **9.4 Tests** in `tests/review/command_review/test_attempts.py`
  - [x] `diff_read: false`; an answer that does not match the schema; no successful tool call; the top-level stream: each not performed. The login stream fails with the login text in the message
  - [x] No answer, then a good one: the second one's findings and the cost of both. No answer twice: not performed, with cost, duration and tool calls on the error
  - [x] The first attempt reads the diff and does not answer, the second answers with no tool call: not performed
  - [x] The stream with no result message: not performed, and the line was sent once
  - [x] The second attempt ends in a process error: the error carries both attempts' cost

  Decided: a crash comes before the attempt's result message, which is where a cost is reported, so the error carries the first attempt's cost; a second test covers an error that brings its own.
  - [x] The deadline passes: `ProviderTimeoutError`. The process exits: `ProviderAPIError`. The connection drops: `ProviderError`
  - [x] Effort: 3

**Commit**: `feat(review): run Claude Code's code-review as a reviewer`

## Task 10 — The recipe option, its identity and the runner

- [x] **10.1 `recipes/recipe.py`** (D1, D2)
  - [x] `ReviewerOptions.command`, whose one allowed value is Task 1's constant. With `tools: false` or with `rules` the recipe does not load, and the error names the reviewer and the reason
  - [x] `Recipe.sends_rules`: false when every reviewer is a command
- [x] **10.2 Identity** (D8)
  - [x] `recipe_hash` includes `command` only when set (`_options_content` in `recipe_record.py`)
  - [x] `StageConfig.command` (`metrology/recall_run_models.py`), default `None`, is set by `stage_config()` from the reviewer's options and enters `config_key` only when set, under its own name so it cannot be read as a `rules_hash`
  - [x] `planned_stages` uses Task 2's hash in place of the template's for a command reviewer
- [x] **10.3 The runner**
  - [x] `RecipeReviewCall.command_call`, default `None`; `_run_reviewer` uses it for a reviewer with `command`, with the arguments it already builds
  - [x] `run_recipe` raises before any call when the recipe has a command and there is no `command_call`, as it does for a missing dedupe call
  - [x] `recipe_review_request` sets it to `run_command_review`
- [x] **10.4 Tests** in `tests/recipes/`
  - [x] An unknown command value; `command` with `tools: false`; `command` with `rules`; `sends_rules` for a command recipe, a mixed one and an ordinary one
  - [x] `test_identity_pins.py` passes without edits. A recipe with `command` has another hash and another stage key than the same one without, and a stored `StageConfig` with no `command` still loads
  - [x] The runner sends a command reviewer to `command_call` and its neighbor to `review_call`; `repeat: 2` calls it twice; a `ReviewNotPerformedError` gives a failed stage with cost, duration and tool calls, logged at WARNING
  - [x] A two-reviewer recipe whose command reviewer fails is incomplete and never PASS; a single one is UNKNOWN
  - [x] Effort: 3

## Task 11 — Refusals the recipe decides

- [x] **11.1 `recipes/model_ref.py`** (D2)
  - [x] In `check_recipe_members`, so a pipeline is refused when it loads: a command reviewer whose alias is not on an SDK profile, has `tool_use = false`, or sets no effort or `none`
  - [x] In `validate_recipe_review`: a template other than `code`; no diff
- [x] **11.2 `benchmark/recall/recipe_dirs.py`** refuses a recipe with `command`, naming the key; `run`, `label` and the case-set report all load through it
- [x] **11.3 Tests**
  - [x] `tests/recipes/test_model_ref.py`: each refusal names the recipe, the reviewer and the reason; a valid one passes; a loader check with no template refuses the alias cases
  - [x] `tests/benchmark/recall/test_repeat_dedupe_refusal.py`: a `command` row
  - [x] Effort: 2

  The recipe refusals are tested in `tests/recipes/test_command_reviewer.py`, not `test_model_ref.py`.

## Task 12 — Refusing the caller's own rules

- [x] **12.1 `recipes/model_ref.py`** (D2): `validate_recipe_review` refuses a command recipe when the caller gave rules, a new keyword that defaults to false and that `resolve_review_model_ref` passes on
- [x] **12.2 Who says so**
  - [x] `sq review code` and `sq review pr`: `--rules`, `--rules-dir`, or `default_rules` in config, and none of them under `--no-rules`. The `rules_dir` config key does not refuse: it says where squadron finds the project's rules (D2). Through a new `_run_review_command` parameter and `_classify_or_exit`
  - [x] The pipeline review action and the pre-run classification: a `rules_content` in the step's config or the run's params, looked up as `_explicit_step_profile` in `classification.py` looks up the profile
- [x] **12.3 Tests**
  - [x] `tests/cli/test_review_recipe.py` and `tests/cli/test_review_pr.py`: `--rules FILE`, `--rules-dir` and `default_rules` each exit 1 with no call; project rules that squadron finds itself, also through the `rules_dir` config key, do not refuse. `sq review code --rules FILE` with no model runs the default reviewer with the rules
  - [x] `tests/pipeline/`: a step with `rules_content` is refused before the run starts and at the step

  Found: a review step has no `rules_content` key, so the text comes from the run's or the pipeline's params. The pre-run tests cover those two; the lookup reads the step's config as well.

  The `sq review code` tests are in `tests/cli/test_review_command_recipe.py`, not `test_review_recipe.py`.
  - [x] Effort: 2

**Commit**: `feat(recipes): add the command reviewer option and its refusals`

## Task 13 — What the review file says

- [x] **13.1 The line** (D8): `recipe_merge.render_stage_section` writes one line under the stage table for each finished run of a command reviewer, with D8's text and the model that answered. A repeated reviewer's line names its run
- [x] **13.2 Rules** (D6), when the recipe's `sends_rules` is false
  - [x] `cli/commands/review_recipe.py` and `pipeline/actions/review.py` set `projectRules` to an empty list
  - [x] `RecipeReviewInfo.sends_rules`, true by default, is set by `merge_recipe` from a new keyword, which its one caller fills from `request.recipe.sends_rules`. When it is false, `format_review_markdown` in `review/persistence.py` replaces `rulesSource` in what `target.frontmatter_fields()` returned with `none`. Every target's fields, `PrTarget`'s included, are rendered there, so the places that build the targets do not change
- [x] **13.3 Tests**
  - [x] `tests/recipes/test_recipe_merge.py`: the line with its values; none for a failed stage; sections of recipes without a command unchanged
  - [x] `sq review code`, `sq review pr` and a pipeline review: `projectRules: []` and `rulesSource: none` for a command recipe in a project with matching rules; the rule files and their source for a recipe that also has an ordinary reviewer
  - [x] Effort: 2

  Decided: a pipeline review of a slice writes no `rulesSource` at all today (it saves with no target), so only `projectRules` changes there. The pipeline test uses a step without a slice, whose target has the field.

## Task 14 — The shipped recipe, end to end

- [x] **14.1 `src/squadron/data/recipes/claude-code-review.yaml`** as in D1, with a comment on what it runs and what it needs (a Claude login). No `keep_categories`
- [x] **14.2** Add it to `SHIPPED` in `tests/benchmark/recall/test_recipe.py`
- [x] **14.3 Tests through both entry points**, with the scripted SDK client of Task 8
  - [x] `sq review code --diff ... --model claude-code-review`: the review file has the line, the findings and the verdict; the record has `command`
  - [x] `sq review code 957 --max 1 --model claude-code-review` starts the loop with the recipe as its reviewer
  - [x] A failed login: verdict UNKNOWN, exit 1, the login text in the output
  - [x] A diff of only `.md` files and one of only `.yaml` files are refused with no call in `sq review code`, `sq review pr` and a pipeline review; `sq review slice` with the recipe is refused
  - [x] Gating (D3): a `pre_existing` finding on a changed line gates; one far from the change moves to "Outside the change"; an `important` one far away moves too; one with `line: null` in a changed file gates

  Decided: a pipeline checks the range without the template's exclusions, so a diff of only config files reached the command. `run_command_review` now checks the range with the full list itself, and D5 says so.

**Commit**: `feat: ship the claude-code-review recipe`

- [x] **14.4 In a pipeline** (D10): `-p review-model=claude-code-review` on `P6`, `-p code-review-model=` on `P56` and `P456`, `-p model=` on `review`, and a user's own pipeline file with the recipe as a code review step's `model`, each load and resolve to the recipe. With nothing named, each shipped pipeline keeps its reviewer
- [x] **14.5 Later rounds**, in `tests/pipeline/test_command_review_rounds.py`: a revise loop shaped like `P6`'s, with real git, a scripted client and a faked judge and reviser, as in `test_later_round_executor.py`
  - [x] The second round's line has the round's range and the earlier finding's title; the file has the "Earlier findings" table, and a finding still open is carried
  - [x] The outcome record (955) names the recipe and `sonnet-high`
  - [x] Effort: 3

**Commit**: `test: cover claude-code-review in pipelines and later rounds`

## Task 15 — Live checks

- [x] **15.1 `tests/providers/sdk/test_command_limits_live.py`**, skipped unless `SQ_LIVE_SDK=1`, with the marks and `HOME` handling of `test_tool_less_live.py`
  - [x] Its config comes from Task 3's `command_agent_config`, in a scratch repository. It asks for one network command, one write and one outside read from D7's list
  - [x] It asserts that each was tried and refused, and that `git status` and the file list are unchanged. A command that was never tried fails the test with a message that says so

  When the reviewer does not follow the added text, ask with a plain prompt in place of the command line and keep the rest of the config: the limits are the config's.

  Result: passes in 15 s. The reviewer followed the added text, so the test sends the real command line.

  Found: three tests in `test_settings_policy.py` failed since Task 14, whose scope check the shared `agent_config_sites.command_review` did not fake. It does now.
- [x] **15.2 Run steps 1 to 6** of the design's Verification Walkthrough with the branch's own `sq`; step 4 is the test of 15.1, step 5 the live pipeline run. Record the verdict, the finding count, the cost, the time and the Claude Code version here
  - [x] Each step gives what the design says. When a step finds a bug in this slice's code, fix it with a test and run the step again
  - [x] Put back slice 955's review file and delete the archived copies steps 1 and 5 made; `git status` shows none of them
  - [x] Correct the walkthrough in the design to what was run
  - [x] Effort: 2

  Results, 20261224, Claude Code 2.1.357, claude-sonnet-5-6 at high effort:

  | Step | Result | Findings | Cost | Time |
  |---|---|---|---|---|
  | 1. `sq review code 955` | CONCERNS | 11 | $1.19 | 228 s |
  | 2. `git status` | only the review file and the archive copies | | | |
  | 3. No login | UNKNOWN, exit 1, the login text | 0 | $0.00 | 3 s |
  | 4. Tool limits | passed | | | 15 s |
  | 5. `sq run review 955`; `P6` dry run | CONCERNS; the param is `claude-code-review` | 7 | $1.18 | 218 s |
  | 6. `P6` dry run, nothing named | the param is `sonnet-high-behavior` | | | |

  Step 3 was wrong as written: `sq` loads `.env`, which gave back the login variable that `env -u` removed, so a normal review ran ($0.99). The variables are now set to nothing. The code needed no change.

  The findings are about slice 955's code. The one all three reviews raised is already #417.

## Task 16 — Docs for the option and the recipe

- [x] **16.1 `docs/PIPELINES.md`**, Recipe reviews
  - [x] The `command` option and what it refuses; the recipe in the shipped list; severity mapping and that this reviewer alone never gives FAIL; only CLAUDE.md rules are read, so other project rules do not gate with it; what is excluded; Sonnet and Opus as the measured models
  - [x] The tool limits (D7): it reads the checkout, runs only the shell commands Claude Code classes as read-only, and is refused writes, network commands and reads outside the checkout. A step's `allowed_tools` does not change them and logs a WARNING
  - [x] How to choose it in a pipeline: a run's `-p review-model=` (`code-review-model` in `P56` and `P456`) and a pipeline file's own `model`; that it is not a default, and that it ties squadron's reviewer on bugs found, with a link to RESULTS 25
- [x] **16.2 `docs/COMMANDS.md`**: `--model claude-code-review` in `sq review code`; in `sq review pr`, that the command reads CLAUDE.md from the pull request's own checkout, so its author can steer the result, even to a PASS that `--post` would publish, and that the title and discussion are not sent
- [x] **16.3 `README.md`** and **`CHANGELOG.md`** `[Unreleased]`: one entry each for the recipe and the option. They say no default changed
  - [x] Effort: 2

The trial README already says that about half the summaries began with a severity, so that correction needs no task.

**Commit**: `docs: describe the claude-code-review recipe`

## Task 17 — Full validation

- [x] **17.1** `ruff format`, `ruff check` and `pyright` across the repository: zero errors. The full `pytest` passes

  Result: 13519 passed, 9 skipped; ruff and pyright clean.

- [x] **17.2** `git diff main --stat` shows no change to `tests/recipes/test_identity_pins.py`, `src/squadron/data/templates/code.yaml`, `src/squadron/review/default_reviewer.py`, `src/squadron/config/keys.py` or any file in `src/squadron/data/pipelines/`
- [x] **17.3** Each success criterion of the design was checked in the task that makes it true. Note any that was not, and check it now

  Checked again here: the severity table, the command's name, flags and tool name are each defined once, and the tests that pin hashes and defaults have no edits. A live `P6` run was not made; D10 replaced it with the live `review` pipeline run (15.2), the `P6` dry run and the loop test (14.5).

- [x] **17.4** The design's walkthrough matches what was run, and `cf validate design` and `cf validate frontmatter` pass

  `cf check --fix` also corrected the status of initiative 360. Its change of architecture 380 to `complete` was undone: that plan still has an open slice.

- [x] **17.5** DEVLOG entry: what shipped, the live checks' numbers, deviations
  - [x] Effort: 1

**Commit**: `docs: close slice 957 validation and walkthrough`
