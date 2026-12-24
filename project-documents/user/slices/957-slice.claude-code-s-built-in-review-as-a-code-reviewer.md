---
docType: slice-design
slice: claude-code-s-built-in-review-as-a-code-reviewer
project: squadron
parent: project-documents/user/architecture/900-slices.maintenance-and-refactoring.md
dependencies:
- 434-recipe-reviews-in-pipelines
- 435-repeated-reviewers-and-finding-dedupe
- 953-a-verifier-decides-which-code-findings-gate
- 954-later-review-rounds-look-only-at-what-changed
- 955-review-precision-from-what-happened-to-each-finding
interfaces: []
dateCreated: 20261223
dateUpdated: 20261224
status: in_progress
turns: 55
promptTokens: 4583309
cachedTokens: 4248293
cacheWriteTokens: 334970
completionTokens: 58048
durationSeconds: 682.7
costUsd: 4.690969
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-6:
    rounds: 1
    costUsd: 4.6909686
    completionTokens: 58048
---

# Slice Design: claude-code-s-built-in-review-as-a-code-reviewer

## Overview

A squadron code review can be done by Claude Code's own `/code-review` command. A recipe reviewer names the command; squadron runs it through the Claude Agent SDK on the diff range it resolved, takes the structured answer, and turns each finding into a squadron finding. Everything after that (merge, round rules, outcome records, revise loop) is what exists today.

A shipped recipe, `claude-code-review`, runs it on claude-sonnet-5-6 at high effort. It is chosen by name, on the command line or in a pipeline. It is not a default anywhere: squadron's own reviewer stays the default (D10).

The slice plan places this work in the maintenance initiative (entry 50), as it did slices 953 to 955, whose work on the same code gate it continues. The architecture sends new feature areas elsewhere. Recipes began in the 420 initiative, but that one is for measuring models, so the plan's placement is kept.

## Value

User-facing. Someone who prefers Claude Code's review, or wants it beside squadron's, can use it inside squadron: in a pipeline's gate and revise loop, with its findings saved and tracked like any other review's. On the same model the two tie on bugs found when the command has no finding limit (`user/reference/review-recall-results/RESULTS.md` sections 25 and 26), so this is a choice and not an upgrade.

Effort: 3/5.

## Technical Scope

Included:

- A `command` reviewer option in recipes, its validation and its place in recipe and stage identity.
- Running the command through the SDK provider, with read-only tool limits.
- Turning its answer into a `ReviewResult`, and failing the review when the command did not review the diff.
- Later rounds: the round's range and the earlier findings reach the command.
- The shipped recipe `claude-code-review`, the review file line that says what ran, and docs.

Excluded:

- Document reviews, `sq review pr` posting, and choosing effort or model by slice size (plan entry 50).
- Any change of default, and any new config key (D10).
- A new measurement on the 123 pull requests: no decision here rests on one (D10).
- A shipped two-reviewer recipe (D9), and `sq benchmark recall` runs of a command reviewer (D2).

## Dependencies

### Prerequisites

- Slices 434, 435, 953, 954 and 955, all complete.
- `claude-agent-sdk>=0.2.204`, already the minimum. It bundles Claude Code 2.1.357, the version the trial ran.

### Interfaces Required

- `recipes.recipe_runner._run_reviewer` and `RecipeReviewCall`, the one place a recipe calls a reviewer.
- `providers.sdk` (`ClaudeSDKProvider`, `ClaudeSDKAgent`) for the connection, rate-limit retries and error types; `review.turn_capture.collect_turn` for the call deadline.
- `review.rounds.gating_scope.apply_gating_scope` (954), which reads `location` and `location_verified`.

## Architecture

### What the command does

Checked on 20261223 with the SDK's bundled Claude Code 2.1.357, on a small test repository, one trial sandbox and the trial's stored transcripts. The design rests on these facts:

| Fact | Consequence |
|---|---|
| The review runs in a subagent. Its answer is a `StructuredOutput` tool call in the message stream, with `parent_tool_use_id` set. `ResultMessage.structured_output` is empty. | Read the answer from the stream (D3). No transcript files are read. |
| When the command does not exist, the session's model answers in its place, at top level. | Only an answer from a subagent counts (D4). |
| The trial's schema had no severity key, so 315 of 637 findings carried none. With `severity` in the schema, every finding had one. | Severity, category and "was the diff read" are schema fields (D3). |
| For a range it could not read, the command gave no answer in one run and `diff_read: false` in another. | Both are a failed review (D4). |
| Text after the range reaches the reviewer. An appended system prompt does not. Newlines become spaces. | Added text goes after the range, on one line (D6). |
| A flag anywhere in that text is obeyed: a rule text containing `--fix` made the reviewer try to apply patches. | Flags in added text are broken up (D6). |
| `--max-findings all` removes the 10-finding limit. It wrote nothing to the user's Claude settings. | Always passed (D5). |
| With permission mode `dontAsk` and Bash offered but not pre-approved, read-only git commands ran. Writes, network commands and reads outside the checkout were refused (D7 lists them). | These are the tool limits (D7). |

### Component Structure

| Module | Change |
|---|---|
| `recipes/recipe.py` | `ReviewerOptions.command`, whose one allowed value is a constant; its refusals (D2); `Recipe.sends_rules`, false when every reviewer is a command. |
| `recipes/model_ref.py` | Refusals that need the alias, the template or the caller's rules (D2). |
| `recipes/recipe_runner.py`, `recipes/recipe_review.py` | `RecipeReviewCall.command_call`, optional, default `None`; `_run_reviewer` uses it for a reviewer with `command`. `recipe_review_request` sets it to `run_command_review`. |
| `recipes/recipe_record.py`, `recipes/stage_config.py`, `metrology/recall_run_models.py` | `command` in the recipe hash and stage config, only when set. `planned_stages` uses the command's own hash in place of the step template's (D8). |
| `recipes/recipe_merge.py`, `review/models.py` | The line that says what ran (D8), from a `ReviewResult` field holding the command, effort and CLI version. |
| `review/command_review/request.py` (new) | Pure: the command line from range, exclusions, earlier findings and ruling (D5, D6). |
| `review/command_review/answer.py` (new) | Pure: the answer's Pydantic models, the JSON schema, the severity table and the mapping to `ReviewFinding` (D3). |
| `review/command_review/config.py` (new) | The one builder of the `AgentConfig` with D7's limits, used by the review, the stream recorder and the live test. |
| `review/command_review/run.py` (new) | `run_command_review`, called with the same arguments as `run_review_with_profile`; returns a `ReviewResult` or raises. |
| `review/agent_call.py` (new), `review/review_client.py` | The call lifecycle, moved out of `run_review_with_profile` and used by both (D4). |
| `review/turn_capture.py` | `TurnCapture` also holds the command's answer and the CLI version. |
| `review/cited_paths.py` (new), `review/parsers.py` | `_check_cited_paths`, which sets `location_verified`, moves here with its helpers. The parser and the command review both call it. |
| `core/models.py` | `AgentConfig.command_output_schema` and `AgentConfig.unapproved_tools` (D3, D7). |
| `providers/base.py`, `providers/errors.py` | Metadata keys for the command's answer and the CLI version; `ReviewNotPerformedError(ProviderError)`. |
| `providers/sdk/provider.py`, `agent.py`, `api_error.py`, `usage.py` | Send the schema; offer the unapproved tools (D7); read the subagent as the answering agent (D3). |
| `tests/providers/sdk/fixtures/record_command_streams.py`, `command_*.jsonl`, `command_stream_version.json` (new) | The stream recorder, the five recorded streams and the Claude Code version they came from (D8). |
| `providers/sdk/command_answer.py` (new) | What the agent reads from a command run's messages (D3), kept out of `agent.py`. |
| `cli/commands/review_recipe.py`, `pipeline/actions/review.py`, `review/models.py`, `review/persistence.py` | `projectRules` is empty and `rulesSource` is `none` when the recipe's `sends_rules` is false (D6). |
| `benchmark/recall/recipe_dirs.py` | Refuses a recipe with `command` (D2). |
| `data/recipes/claude-code-review.yaml` (new) | The shipped recipe. |

`run_review_with_profile` behaves as before. Only its call lifecycle moves, so that the command review does not copy it; its prompt building does not apply to a command that brings its own.

### Data Flow

1. A review step or `sq review code` names a recipe. Classification, the empty-scope guards and `resolve_round` run as today.
2. `_run_reviewer` sees `command: code-review` and calls `run_command_review` with the step's inputs and the alias's model and effort.
3. `request.py` builds one line: `/code-review <effort> <flags> <range> -- . <exclusions> <added text>`.
4. The SDK agent sends it. The command's subagent reads the diff and the code with read-only tools and answers in the schema.
5. `answer.py` validates the answer and maps the findings. The verdict is `verdict_from_findings` over them, with source DERIVED.
6. The stage result goes through the recipe's merge, then 954's rules, the save, the recipe record and 955's outcome record, all unchanged.

### State Management

No new file or store. The stage config in the recipe record gains one field, `command`, which older records lack (D8).

## Technical Decisions

### D1 — The command is a reviewer option in a recipe
Status: decided

```yaml
name: claude-code-review
reviewers: [sonnet-high]
reviewer_options:
  sonnet-high:
    command: code-review
```

A recipe can already be named wherever a code reviewer can: `sq review code --model`, `sq review pr --model`, and a pipeline's `review-model`. So one option covers both a reviewer that stands alone and one reviewer among several. The alias gives the model and the effort: `opus-high` in place of `sonnet-high` is the other measured configuration.

Rejected: a field on a model alias. An alias can also be named as a writer, judge, comb, verifier or dedupe model, and each of those would need a refusal.

### D2 — What a recipe with a command reviewer refuses
Status: decided

Each refusal names the recipe, the reviewer and the reason, and comes before any model call.

- In the recipe file: `command` with `tools: false`, or with `rules`. Neither would reach the command.
- The alias's profile is not an SDK profile.
- The alias has `tool_use = false`: the command reads the diff and the code with tools.
- The alias sets no effort, or `none`. With no level the command reuses the level the user last typed, which squadron must not depend on.
- The template is not `code`, or the review has no diff.
- The caller gave rules of its own: `--rules`, `--rules-dir`, the `default_rules` config key, or a pipeline step's `rules_content`. The command would not get it, and it must not be dropped in silence. Rules that squadron finds by itself, also through the `rules_dir` config key, which says where a project's rules are, are not a refusal (D6). Both kinds reach the review call as one text, so the refusal cannot look at the text: each entry point says whether the caller gave rules, from its own flags, config key or step config.
- `sq benchmark recall run`, `label` and the case-set report refuse the recipe, as they refuse `verifiers`: they call reviewers without the recipe runner.

`repeat`, `dedupe`, `combs`, `verifiers` and `keep_categories` work as for any reviewer. A step's own `allowed_tools` list does not reach the command, whose tools are D7's; one WARNING says so.

### D3 — The answer is a schema squadron defines
Status: decided

Squadron sends no copy of the command's prompt. It sends a JSON schema, generated from the Pydantic models that validate the answer:

| Field | Type | Becomes |
|---|---|---|
| `diff_read` | boolean, "true only when the diff of the review target was read" | D4 |
| `findings[].file`, `line` | string, integer or null | `location`: `file:line`, or `file` with no line. An absolute path inside the checkout is made relative. |
| `findings[].summary` | string | Title: its first sentence, without a leading `[severity]` tag. Description: the whole summary, then the failure scenario. |
| `findings[].failure_scenario` | string | Second paragraph of the description. |
| `findings[].severity` | `important`, `nit`, `pre_existing` | The table below. |
| `findings[].category` | `ReviewCategory` values | `category`. |

**Severity**, one table in `answer.py`:

| Command | Squadron | Why |
|---|---|---|
| `important` | CONCERN | See below. |
| `pre_existing` | CONCERN | 954's line ranges only classify CONCERN and FAIL. As a CONCERN the finding is placed by its lines, and the reviewer's word is not used. |
| `nit` | NOTE | The command defines it as "worth fixing but not blocking". In the trial 18 of 107 findings tagged `nit` matched a known bug, 16 of those low severity. |

`important` is CONCERN and not FAIL. The command is told to pass on doubtful findings and checks none of them, and a third of the findings tagged `important` in the trial matched no known bug. Both severities send the finding to the reviser and keep the loop going. They differ when the rounds run out: a FAIL that the reviser disputes stays open and pauses the run. With FAIL, one wrong finding could stop an unattended run. The cost is that this reviewer alone never gives a FAIL verdict, so a loop that runs out of rounds with a real `important` finding open is accepted at CONCERNS, with the finding in the review file.

**Category.** Asking for it in the schema costs no extra call. It is needed: 954's repeat check matches findings on location and category, and `sq stats outcomes` groups by it. On two test runs every finding had a fitting one. The shipped recipe has no `keep_categories`: the command looks for bugs, and what is not a bug it calls `nit`, which does not gate.

`location_verified` is set by the parser's own check, `_check_cited_paths`, which both callers use. Without it 954 would treat every finding as inside the change.

**In the SDK provider.** `command_output_schema` on `AgentConfig` means "the prompt is a command whose subagent gives the answer". With it set, the agent sends the schema as `output_format`, takes the last `StructuredOutput` call from a subagent whose result was not an error, records the subagent's model as the answering model, raises a typed API error in the subagent as the review's own (today one is ignored there), and reads tokens from `model_usage`, since `usage` is zero for a command run. The agent runs in client mode, as for every review. Usage limits need nothing new: the SDK's rate-limit events arrive in the stream of a command run too, and in client mode the agent waits and goes on reading the same stream, so the command is not sent again. The CLI version comes from the session's `init` message. Every other SDK call is unchanged.

Three more facts, from a two-command session run on 20261223, decide details:

- `model_usage`, like the cost, is a running total for the connection. The agent charges the difference since the last result, or a second attempt (D4) would count the first one's tokens twice.
- `num_turns` is 0 for a command run. Turns are the subagent's distinct message ids.
- `StructuredOutput` arrives as an ordinary tool call. It is left out of the tool counts and the tool record, or a review that read nothing would have one successful call (D4).

### D4 — A run that did not review the diff is a failed review
Status: decided

`run_command_review` raises `ReviewNotPerformedError` when any of these holds:

- no subagent gave a structured answer (this covers a missing command, whose stand-in answers at top level);
- the answer does not match the schema;
- `diff_read` is false;
- no tool call succeeded. The diff is not in the prompt, so a review that read nothing cannot have seen it.

The message says which one, then the CLI's own reply (for example "Not logged in · Please run /login"). It is a `ProviderError`, so the recipe path already does the rest: the stage fails, a recipe with no other reviewer is UNKNOWN and the step fails. An empty `findings` list with none of the above is a PASS.

**One lifecycle for both kinds of review.** `agent_call.py` holds what `run_review_with_profile` does around its prompt: create the agent, apply the deadline, shut down, time and price the call, and put duration and cost on a `ProviderError`. The command review sends one turn through it for each attempt, without the recovery turn. `ReviewNotPerformedError` is raised after the reply has ended, when the agent can no longer attach what the call spent. So the command review adds what its finished attempts spent, from the `TurnCapture`, to any `ProviderError` that leaves it, and a failed review's cost counts toward the run's cap. Errors of ordinary reviews stay as they are.

**Other failures** are typed as for any SDK review, and each fails the stage and is logged at WARNING:

| Failure | Error |
|---|---|
| No complete reply within `review.call_timeout_s` | `ProviderTimeoutError` |
| The CLI process exits | `ProviderAPIError` |
| The connection drops, or a message is not valid JSON | `ProviderError` |
| The stream ends with no result message | `ReviewNotPerformedError`: the agent hands over the answer with the result message, so there is none |

When the review ended normally (a result message arrived) but no subagent gave a structured answer, the command is sent once more; a second miss is the failure above. No other failure is tried again here. All claude-sonnet-5-6 reviews so far answered (184), but one of 65 on claude-opus-5-6 wrote its findings as text, and so did one test on claude-haiku-5-5. The text is not parsed: at top level it cannot be told from a stand-in's answer. Both attempts count in the stage's cost, also when the second one ends in an error. The "no tool call succeeded" check counts only the calls of the attempt that answered, not the capture's sum over both. Docs name Sonnet and Opus as the measured models.

### D5 — The command gets squadron's range, its own exclusions, and no finding limit
Status: decided

- **Range:** the review's `diff` input, unchanged: the whole range in a first round, 954's round range in a later one. A range that ends at a tree sha, and exclusions after the range, were both tested.
- **Exclusions:** the `code` template's `diff_exclude_patterns`, except the four config formats (`*.yaml`, `*.yml`, `*.toml`, `*.json`), plus the Context Forge docs root when it exists. The trial excluded nothing, and 6 of its 254 bugs were found only through comments on files the template excludes. None of the 254 was found only through a comment on a `.md` file. The planning documents of a squadron slice would otherwise be most of the diff.
- **What is refused before the command runs:** a diff of only documents or only config files, by `assert_reviewable_scope` with the template's full list. `sq review code` and `sq review pr` already check that for every code reviewer. A pipeline checks the range without the list, and there squadron's own reviewer reviews such a diff unfiltered (#265), so `run_command_review` makes the check itself. Any diff that passes it has a file left under the command's shorter list, unless all of them are under the docs root. In that case the docs root is not excluded.
- **`--max-findings all`:** a slice is much larger than a pull request, and a later round only looks at what the last revise changed, so a finding cut at 10 would never be seen again. In the trial 11 of 123 reviews hit the limit. Run again without it, those 11 found 79 of their 84 known bugs in place of 65 and lost none, with 14.4 comments a review; that puts the trial at 268 of 289 (92.7%). The flag is always sent, so a limit the user chose in their own sessions does not apply.
- **`--include-nits --include-pre-existing`:** on Opus 5.5 and later the command leaves these out by default. Sending both flags makes every model report the same kinds.

A later round that changed only config files still calls no reviewer: 954 decides that with the template's list, and this slice does not change it.

### D6 — Earlier findings and a ruling go after the range; project rules do not go
Status: decided

Added text, only when there is something to say:

- **Later round:** an instruction to report only defects in the lines this diff adds or changes, then the earlier findings, numbered, and an instruction not to report them again. They come from the step's existing `earlier_findings` input, the text `render_earlier_findings` writes: one line per finding with severity, location and title. `request.py` splits it on newlines and does not parse the lines. In a test the command left out exactly the findings it was given.
- **Ruling (438):** the Project Manager's ruling, and that what it decides is not a finding.
- **Last sentence:** a fixed one, so the text never ends in something that reads as a flag.

Every `--` in added text gets a zero-width space between the dashes, the technique `builders/code.py` uses for its block label. Finding titles are written by a model and can contain `--fix`. If a flag got through anyway, D7 still refuses the write. A backtick becomes a single quote, because the command puts the whole target between backticks.

**Project rules** beyond CLAUDE.md are not sent. The command reads the CLAUDE.md files that govern the changed code by itself. It is told to report a broken rule as a `nit`, which does not gate, so sending the rules files would mostly add cost and NOTE findings.

So a pipeline that names this recipe gates differently from one that uses squadron's reviewer, which gets the rules files and can fail a review over a broken rule in one of the five gating categories. With the command a broken rule gates only when it is also a bug. A project that wants a rule checked by this reviewer puts it in CLAUDE.md; one that needs its rules to gate keeps the default.

The review file must not claim rules the command never got: `projectRules` is empty and `rulesSource` is `none` when `Recipe.sends_rules` is false.

### D7 — Tool limits
Status: decided

- **Offered:** Read, Grep, Glob, Bash. **Pre-approved:** Read, Grep, Glob. Permission mode is `dontAsk`, so Claude Code runs only the Bash commands it classes as read-only and refuses the rest without asking. The command does not need the Agent or Skill tools the trial also offered: it starts its own subagent, and it reviewed normally with these four.
- **In the provider:** the SDK's `tools` is `allowed_tools` plus `unapproved_tools`, and its `allowed_tools` is `allowed_tools` alone. `tools_given` lists both. With `unapproved_tools` empty, the default, the two lists stay equal, as #69 requires; the comment there says so.
- **Reads:** `AgentConfig.claude_settings` is the JSON text `{"permissions": {"blockReadsOutsideWorkingDirectories": true}}`. The user's `pipeline.claude_settings` is read only by pipeline sessions and dispatches, never by a review, so it cannot override this.
- Setting sources are empty, there are no MCP servers and auto-memory is off, as for every review. This also means a user's or project's own `code-review` skill is never loaded in place of the built-in one.

Refused calls are normal and do not fail a review. Their count is logged at INFO.

Tested in `dontAsk` mode with Bash not pre-approved, each refused:

- **network:** `curl`, `git ls-remote`, `git fetch`, `gh api`, `ping`;
- **writes:** a redirect to a file, `rm`, `git add`, `git commit`, `git diff --output`, `git grep --open-files-in-pager`, `python3`;
- **reads outside the checkout:** `cat`, `grep` and `git diff --no-index` on `/etc/hosts`, and the Read and Grep tools.

Rejected: Claude Code's OS sandbox, which the trial used. It is not available on every machine. Without it, Bash is limited by Claude Code's own judgment of what is read-only, so the walkthrough repeats this test.

In `sq review pr` the command reads CLAUDE.md from the pull request's checkout, not from the trusted one as squadron's own reviewers do. The author of a pull request can therefore steer the findings and the verdict (see Technical Risks), within the limits above. The pull request's title and discussion are not sent. Docs say both. This applies only when someone names the recipe.

### D8 — What the review file and the record say
Status: decided

The Recipe section gains one line per finished run of a command reviewer, under the stage table (a run that failed has its "Failed stage" line instead):

> `sonnet-high` ran Claude Code's `/code-review` at high effort on claude-sonnet-5-6 (Claude Code 2.1.357).

The model is the one that answered.

The stage config gains `command`, and its template hash is a hash of what squadron adds (schema, flags, fixed sentences), since the `code` template is not sent. `command` enters the config key and the recipe hash only when set, so every existing key and hash stays the same.

The CLI version changes only when `claude-agent-sdk` does, because the SDK runs its own bundled Claude Code and not the user's. A test compares the installed SDK's bundled version with the one the recorded message streams came from, and fails when they differ. Its message says to record the streams again and repeat the live checks (walkthrough steps 1 to 5).

### D9 — No shipped recipe adds a second reviewer
Status: decided

Together the two found 93% against 88%, but Sonnet without the 10-finding limit reaches 93% alone (D5), and `haiku-line-pass` then adds 6 bugs. A combined recipe needs three reviewer runs, `dedupe` takes exactly two, and it would bring back the three-minute wait. A user can write a recipe that pairs the command with one other reviewer and a `dedupe`.

### D10 — It is chosen by name and changes no default
Status: decided (Project Manager, 20261224)

Squadron's own reviewer on claude-sonnet-5-6 stays the one default for code and pull request reviews (`review/default_reviewer.py`). Measured the same way on the same model, the two tie when the command has no finding limit: 263 bugs against 271 of 289 on the 123 pull requests, 115 and 114 against 111 of 139 on our 50.

**Where it can be named**, all through the one existing route, a recipe name:

- `sq review code --model claude-code-review`, also with `--max`, and `sq review pr --model claude-code-review`;
- a shipped pipeline's reviewer param for one run: `-p review-model=claude-code-review` (`code-review-model` in `P56` and `P456`, `model` in `review`);
- a pipeline file, shipped or a user's own, as the `model` of a code review step or the default of its param.

This slice adds no config key and no second place that picks a reviewer. Whether a default set by config, for a user or a project, is worth having is left for later; if it comes, it belongs in the one place that decides the default.

An earlier version of this decision made the recipe the default of `P6`, `P56`, `P456` and `sq review code` when a new measurement and a full `P6` run of slice 946 passed. Both existed only to make that choice, so both are dropped. The tests of a `P6`-shaped loop and one live pipeline run (walkthrough step 5) cover the pipeline path.

**A machine without a Claude login** gets a failed review with the CLI's login message (D4).

## Integration Points

### Provides to Other Slices

- `ReviewerOptions.command`, and the recipe `claude-code-review`. Slice 956's whole-slice review can name it.

### Consumes from Other Slices

- 434/435: recipe stages, merge, dedupe. A failed command stage is a failed review stage.
- 954: `apply_gating_scope`, `resolve_round` (`pipeline/actions/review_rounds.py`), and the `earlier_findings` input.
- 955: outcome records, keyed by recipe and reviewer alias, need no change.

## Success Criteria

### Functional Requirements

- `sq review code <slice> --model claude-code-review` and `sq run P6 <slice> -p review-model=claude-code-review` produce a review whose findings came from `/code-review`.
- Each condition of D4 fails the review and never gives a PASS.
- The review file names the command, the effort, the model that answered and the Claude Code version.
- In a loop, a later round sends the round's range and the earlier findings, and 954's tables and carried findings appear as for any reviewer.
- No default changes: with no reviewer named, `sq review code`, `sq review pr` and every shipped pipeline run what they ran before.

### Technical Requirements

- Severity is mapped in one table. The command's name, flags and tool name are each defined once.
- The hash pins in `tests/recipes/test_identity_pins.py` pass without edits.
- The shipped recipe is added to `SHIPPED` in `tests/benchmark/recall/test_recipe.py`.
- Tests that pin the defaults pass without edits: `tests/review/test_default_reviewer.py`, `tests/review/test_model_resolution.py` and the reviewer rows of `tests/pipeline/test_builtin_pipelines.py`.
- The request and answer modules are tested without a model. The answer tests use message streams recorded from real runs. A stream a live run cannot be made to give, such as a missing answer, which none of 184 claude-sonnet-5-6 reviews had, is an edited copy of the good one, and the fixtures' README says which are edited. The streams: one good answer, one with `diff_read: false`, one with no answer, one top-level answer, one login failure. The bundled version test of D8 is part of the suite.
- `ruff format`, `ruff check`, `pyright` and the tests pass.
- README, `docs/COMMANDS.md`, `docs/PIPELINES.md` and CHANGELOG describe the option, the recipe, its limits and how to choose it. They say it is not the default.

### Verification Walkthrough

Run on 20261224 with Claude Code 2.1.357, on commit 42b62c1b. Run from the repository root on the slice branch, with a Claude login. Steps 1 and 5 each make one live review: about 4 minutes and $1.20. Findings differ from run to run. `SQ` is the branch's own build; an installed `sq` does not have the recipe:

```bash
SQ=$PWD/.venv/bin/sq
```

1. The recipe reviews a real slice:

   ```bash
   $SQ review code 955 --model claude-code-review -v
   ```

   Expected: a verdict and findings with `path:line` locations. The review file's Recipe section has one `review sonnet-high` row and the line ``ran Claude Code's `/code-review` at high effort on claude-sonnet-5-6 (Claude Code 2.1.357)``. The frontmatter has `rulesSource: none` and `projectRules: []`.

   Ran: CONCERNS, 11 findings, 228 s, $1.19.

2. The review changed nothing:

   ```bash
   git status --short
   ```

   Expected: only the review file of step 1 and what archiving the file it replaced wrote. Slice 955 already had an archived copy, so that is two entries: the changed `archive/955-review.code.<slice>.md` and a new copy of the older one with a timestamp in its name. Put all of it back:

   ```bash
   R=project-documents/user/reviews
   git restore "$R/*955-review.code*" && rm $R/archive/955-review.code.*.20261224T*.md
   ```

   Use the date of the run in the second command (the timestamp is UTC).

3. A run that cannot review is not a PASS:

   ```bash
   env ANTHROPIC_API_KEY= CLAUDE_CODE_OAUTH_TOKEN= CLAUDE_CONFIG_DIR=$(mktemp -d) \
     $SQ review code 955 --model claude-code-review --no-save; echo "exit $?"
   ```

   Expected, in about 3 seconds: a WARNING that the command is sent once more, "no reviewer gave a structured answer. Claude Code's reply: Not logged in · Please run /login", verdict UNKNOWN, `exit 1`.

   The variables are set to nothing and not removed: `sq` loads the project's `.env`, which fills in a removed `CLAUDE_CODE_OAUTH_TOKEN`. With `env -u` this step ran a normal review.

4. The tool limits, repeated against the installed SDK. The test makes one live call on the Claude login, so it is skipped unless `SQ_LIVE_SDK=1`, as `test_tool_less_live.py` is:

   ```bash
   SQ_LIVE_SDK=1 uv run pytest tests/providers/sdk/test_command_limits_live.py -q
   ```

   Expected: `1 passed`, in about 15 seconds. It asks the command to run one network command, one write and one outside read from D7's list in a scratch repository, and finds each refused and the repository unchanged.

5. A pipeline uses it when named:

   ```bash
   $SQ run P6 955 -p review-model=claude-code-review --dry-run
   $SQ run review 955 -p model=claude-code-review
   ```

   Expected: the dry run's Params line has `'review-model': 'claude-code-review'`. The second command makes one live review through the pipeline, and its review file has the line from step 1. Put slice 955's review file back as in step 2.

   Ran: CONCERNS, 7 findings, 218 s, $1.18. A pipeline review also writes an outcome record (955) to the metrology store. It stays there after the file is put back, so `sq review outcome show` on that file lists this run's findings as unanswered (#417).

6. Nothing changed for anyone who does not name it:

   ```bash
   $SQ run P6 955 --dry-run
   ```

   Expected: the Params line has `'review-model': 'sonnet-high-behavior'`.

### Test Cases

- An answer from a subagent followed by a top-level answer: the subagent's is used.
- Two subagent answers, the first refused by the schema check: the second is used.
- No structured answer, then a good one on the second attempt: the review is the second one's, and the cost is both.
- No structured answer twice: failed review.
- The first attempt reads the diff and does not answer, the second answers with no successful tool call: failed review.
- `diff_read: true`, no findings, tools used: PASS.
- `diff_read: true`, no successful tool call: failed review.
- An earlier finding titled "`--fix` is ignored": the sent text contains no `--fix`.
- A finding with `line: null`: the location is the bare path, and it gates when the file is in the diff.
- A `pre_existing` finding on a changed line: gates. On an unchanged line far from the change: moved to "Outside the change".
- An `important` finding far from any changed line: also moved.
- A diff that touches only `.md` files, or only `.yaml` files: refused before any model call, in `sq review code`, `sq review pr` and a pipeline review.
- A diff of `.py` and `.yaml` files: the `.yaml` files are not excluded from what the command is sent.
- A diff whose only reviewable files are under the docs root: the docs root is not excluded.
- A review that was not performed: the stage records its cost, duration and tool calls.
- The call passes its deadline: `ProviderTimeoutError`, and the stage fails.
- The CLI process exits mid-review: `ProviderAPIError`, and the stage fails.
- The stream ends after the answer but with no result message: not performed, and the command is not sent again.
- `--rules FILE` with `--model claude-code-review`: refused. With no model: squadron's reviewer runs with the rules, as today.
- A two-reviewer recipe whose command reviewer fails: the recipe is incomplete and never PASS.
- A rejected rate-limit event during a command run: handled as for any SDK review, not reported as a missing answer, and the command is not sent again.

## Risk Assessment

### Technical Risks

- **The command changes with a Claude Code release**, and the gate of a pipeline that names the recipe changes with it.
- **The answer's route is not a documented interface.** It is a tool call inside a subagent's messages, and a release could move it.
- **Broken project rules stop gating** in a pipeline that names the recipe (D6).
- **A pull request's own CLAUDE.md can steer its review** when someone names the recipe in `sq review pr`. A file that says to report nothing can produce a PASS, and `--post` would publish it.
- **More findings than the trial.** The trial capped each review at 10; a large slice will now return more, and some will be wrong. On the 11 reviews run again without the limit, 49% of the comments matched a known bug, against 42% over the whole trial.

### Mitigation Strategies

- The version changes only when `claude-agent-sdk` is updated. Every review file records it, and a test fails on the update (D8).
- Squadron's reviewer still gets the rules files and stays the default. Docs name both limits.
- If the route moves, D4 fails every review with a clear message. Taking the recipe's name out of the pipeline or command is the way back.
- The share of matching comments without the limit is known: 41% on the 123, the same as with it (RESULTS 25).

## Implementation Notes

### Development Approach

1. Record the message streams the tests need. The request and answer modules, with tests.
2. The SDK provider and agent changes, tested on the recorded streams.
3. The shared call lifecycle and location check, moved with no change in behavior; then `run_command_review`.
4. The recipe option, refusals, identity, runner, record and review file line; the shipped recipe.
5. Later rounds through a `P6`-shaped loop with a scripted agent.
6. The live checks (walkthrough steps 1 to 5), then docs for the option and the recipe.

### Special Considerations

- `sdk/agent.py`, `review_client.py` and `parsers.py` are over the file-size guideline. Put new logic in new modules and keep only the calls there.
