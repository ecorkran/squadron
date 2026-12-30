---
docType: tasks
slice: repeated-reviewers-and-finding-dedupe
project: squadron
lld: user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md
dependencies:
- 430
- 434
projectState: Slices 430 and 434 complete; 0.24.40 released. Slice 435 design reviewed
  and revised (dedupe check of 2026-11-29 stored). Target is main (git.integration_branch
  empty).
dateCreated: 20261129
dateUpdated: 20261129
status: complete
turns: 79
promptTokens: 8681075
cachedTokens: 8388849
cacheWriteTokens: 292078
completionTokens: 82343
durationSeconds: 844.3
costUsd: 6.95974
usageRounds: 4
pricedRounds: 4
usageByModel:
  claude-opus-5-5:
    rounds: 4
    costUsd: 6.959740200000001
    completionTokens: 82343
revision_number: 3
---

## Context Summary
- Working on slice 435. A recipe can run one reviewer twice (`repeat: 2`) and have a cheap model (`dedupe: <alias>`) merge the duplicate CONCERN and FAIL findings before the review is written. It ships `haiku-xhigh-x2`, the default for the first design and tasks review in `P4`, `P5`, `P45`, `P456` and `P56` (D11). Design: `user/slices/435-slice.repeated-reviewers-and-finding-dedupe.md`. Its D-numbers (D1 to D11) are cited below and not repeated here, so read the cited decision before each task.
- Paths: source modules are relative to `src/squadron/`, tests are relative to the repo root, and `user/...` documents are under `project-documents/`.
- Excluded (design Technical Scope): concurrent stages (#372), `repeat` above 2, `repeat` with `combs`, dedupe across different reviewers, merging NOTE and PASS findings, case-set benchmarking of these recipes (refused), the vote filter, `conflicts_with` (438), and stage timeouts.
- Shapes this file settles. The design leaves each of these to implementation.
  - **Stage identity.** `RequiredStage` gets `repeat: int = 1`. The dedupe stage is `RequiredStage(StageKind.DEDUPE, <dedupe alias>, (), 1)` and is last in `required_stages`. `stage_alias` already returns `stage.reviewer` for a stage that is not a comb, so the dedupe alias comes back with no change there.
  - **Group members.** `metrology/recipe_review_models.py` gains `DedupeMember(repeat: int, finding_id: str)`. `RecipeStage.groups` is `list[list[DedupeMember]]`, and `finding_id` is the id the finding has in its own repeat's review stage (`F1`...).
  - **Dedupe stage findings.** The dedupe stage's `findings` are the findings it was sent, each with `finding_id` set to its call label (`A1`, `B2`...). This is the same as a comb stage, which records what it was given. The "count before" is `len(findings)`, and the "count after" is that minus the sum of `len(group) - 1`.
  - **Labels.** `RecipeStageResult` gets `repeat` and `repeat_count` (the reviewer's total runs, 1 when it is not repeated). The label is `review haiku-xhigh, 2 of 2` when `repeat_count > 1`, and unchanged otherwise. The dedupe label, `dedupe haiku`, comes from the existing formula.
  - **One member list.** `Recipe.member_aliases` (reviewers, then combs, then the dedupe alias when set) replaces the hand-built lists in `plan_recipe` and `pipeline/classification.py:480`. `check_recipe_members` keeps its own role-labelled pairs (Task 9).
- What depends on what this slice changes. Each item is handled in the task that changes it:
  - `recipe_runner.py` zips `required_stages` with `plan.planned` (`strict=True`) and keys configs by `RequiredStage`.
  - `recipe_merge._counts` and `stage_config.planned_stages` branch only on REVIEW and COMB.
  - `RecipeProgress.complete` is true only when every stage is OK.
  - `real_work.chain_counts` pairs combs to reviews by reviewer name.
  - `replay/runner.py` runs `P4` and `P5` with `-p review-model=<reviewer>` (Task 17).
  - The benchmark's REVIEW/COMB dispatches (`run_loop.py`, `stage_runner.py`, `stage_identity.STAGE_TEMPLATES`, `run_plan.py`) never see DEDUPE, because Task 15 refuses these recipes before planning. They are not changed.
- Existing tests: mechanical updates (a changed signature, a moved name, a pinned set, a count, row text or a column position) are made in the task that makes the change. A test may change what it asserts only where a named design decision reverses the behavior it pins. The implementer notes each such test under its task. The one known reversal is `test_document_and_code_reviews_use_separate_params` (D11, Task 17).
- Tests run no model: the review call, the dedupe call and the record sink are injected, and `tests/recipes/support.py`'s `ScriptedReviewCall` already scripts by (alias, call index). The only model calls are Task 19's live review.
- Gates before every commit: `ruff format`, `ruff check`, `pyright` (zero errors), and the touched area's tests. Nothing here pushes or merges.
- Large files: `recipe_runner.py` is 327 lines, already over the guideline. Task 6 moves its stage-run context into a new module, so the dedupe stage (Task 12) goes in its own module and the runner shrinks. `pipeline/classification.py` (823 lines) gains only a few lines in `_review_recipe_row`.
- Effort 4/5. Next planned slice: 438 (pause a review loop on a parent conflict). It extends `recipes/dedupe.py`.

## Tasks

### Task 1: Branch
- [x] Read the target with `cf config get git.integration_branch` (its value, or `main` when empty), and check it out. If `git status --short` lists this task file, commit it there by path as `docs: revise slice 435 tasks`
- [x] Create `435-slice.repeated-reviewers-and-finding-dedupe` from the target and switch to it
- [x] Before any code edit, record `recipe_hash` and the planned stage `config_key`s of the shipped `haiku-line-pass` (it has `reviewer_options` but is not in `PINS`). Add it to `PINS` and to `SHIPPED_NAMES` in `tests/recipes/test_identity_pins.py`. Update the module docstring: this pin was recorded before slice 435, and guards that a recipe without `repeat` or `dedupe` keeps its hash

### Task 2: Record fields for repeats and dedupe (D2, Database / Storage Schema)
- [x] `metrology/recall_run_models.py`: add `StageKind.DEDUPE = "dedupe"`
- [x] `metrology/recipe_review_models.py`: add frozen `DedupeMember(repeat: int, finding_id: str)`. `RecipeStage` gains `repeat: int = 1` and `groups: list[list[DedupeMember]] = []`. Update the module docstring, which says it "adds no enum"
- [x] Tests in `tests/metrology/test_recipe_review_models.py`:
  - [x] A record JSON written before this slice, with no `repeat` or `groups` keys, loads with `repeat == 1` and `groups == []`
  - [x] A record with a DEDUPE stage, groups and `repeat: 2` round-trips equal
  - [x] Existing metrology and benchmark tests pass (no test counts `StageKind` members)

### Task 3: The `groups` output kind and the `dedupe` template (D5)
- [x] `review/templates/__init__.py`: add `TemplateOutput.GROUPS = "groups"` and update its docstring. `_resolve_output` already accepts any member
- [x] `review/review_client.assemble_system_prompt`: for a `GROUPS` template, return `template.system_prompt` alone, with no structured-output text, invented-gates criterion, rules or no-tools notice. Every other kind is unchanged. Review recovery already runs only for `TemplateOutput.REVIEW` (`review_client.py:380`). The one retry after an empty final turn still runs for every kind, as it does for the comb; a reply it cannot parse is a D7 failure
- [x] `review/review_client.run_review_with_profile`: for a `GROUPS` template nothing is added after that. It does not call `_inject_file_contents` (which on a provider that cannot read files tests every input, `findings` included, as a path, and appends the conventions file when `review.inject_conventions` is on) and adds no docs-root note (added today whenever the provider reads files, which the `sdk` profile behind `haiku` does). What reaches the provider is the template's system text and the built prompt, unchanged
- [x] Add `data/templates/dedupe.yaml`, taken from `user/reference/review-recall-results/20261129-dedupe/dedupe_spike.py`:
  - [x] `name: dedupe`, a `description`, and `permission_mode` as `comb.yaml` sets it (the loader also requires `system_prompt` and `allowed_tools`, set below)
  - [x] `system_prompt` is the script's `SYSTEM`, character for character. Use a block style with no trailing newline (`|-`) or a quoted string
  - [x] `prompt_template` is the script's `INSTRUCTIONS` as Python evaluates it (each line-ending `\` inside the string joins two lines with no newline, so write those lines joined), then `\n`, then `{findings}`, with no trailing newline. `prompt_for` joins `INSTRUCTIONS` and the finding blocks with `"\n"`, and `INSTRUCTIONS` ends in `Findings:\n`. `build_prompt` calls `str.format`, so the literal JSON braces in the instructions are doubled. One required input, `findings`
  - [x] `output: groups`, `allowed_tools: []`, `setting_sources: []`, and a leading comment naming the measured script and containing "Deliberately NO tool_exclude_patterns" with its reason (the call has no tools and reads nothing)
- [x] Tests:
  - [x] `tests/review/test_tool_exclusions.py`: add `dedupe.yaml` to `NON_EXCLUDING_TEMPLATES` with its reason. `test_every_builtin_template_is_classified` and `test_each_omission_carries_its_reason_in_the_yaml` pass
  - [x] Template globs pass with the new file: `test_no_builtin_template_loads_claude_settings` (`tests/review/test_templates.py`) and `test_every_shipped_review_template_accepted` (`tests/providers/codex/test_agent.py`)
  - [x] `tests/review/test_review_client.py`: `assemble_system_prompt(dedupe, "some rules", no_tools=True)` equals the template's system text exactly. Beside `test_decisions_reply_gets_no_review_recovery`, add the same test for a `GROUPS` template
  - [x] `tests/review/test_review_client.py`: drive `run_review_with_profile` with the dedupe template on a provider that reports `can_read_files=True`, from a directory that has `project-documents/`. The `instructions` the provider receives equal the template's system text exactly. With `review.inject_conventions` on, the prompt it receives equals `build_prompt`'s output, with no conventions file appended. Repeat on a provider that reports `can_read_files=False`: the prompt again equals `build_prompt`'s output

### Task 4: `recipes/dedupe.py`: label, render, parse, merge (D6, D7)
- [x] New module, with no provider code and no import above `recipes/` (`tests/recipes/test_import_boundary.py` enforces this):
  - [x] `label_findings`: run 1's kept findings are `A1, A2...` and run 2's are `B1, B2...`, in their order. It maps each label to its `DedupeMember`
  - [x] `render_labeled_findings` (distinct from `comb_call.render_findings`, which has the comb's format): one block per labeled finding, `f"{label} [{severity}] {title}\n  location: {location}\n  {description}\n"` with the description's whitespace collapsed, and the blocks joined by `"\n"`. These are `prompt_for`'s blocks. A missing location renders as the script would (`None`)
  - [x] `parse_groups(reply, labels)`: parses the text from the first `{` to the last `}` as JSON and reads `"groups"`. It raises a `DedupeReplyError` whose reason names the failure for each D7 case: no JSON object, unparsable JSON, a missing or malformed `groups`, a label naming no finding, a label in two groups or twice in one, a group of fewer than two labels, and a group whose labels all come from one run
  - [x] `merge_group(group, sources) -> ReviewFinding`: D6. `group` is the group's `DedupeMember`s, and `sources` maps each repeat to its `ReviewerOutcome.source` (finding id to `ReviewFinding`); a member's index in its run gives the tie-break. The representative is the highest severity, then the lower run, then the earlier finding. It keeps the representative's title, description, location and category, and appends one `Also raised in run <n>: "<title>" (<location>)` line per other member. No other field is copied
- [x] Tests in `tests/recipes/test_dedupe.py`:
  - [x] One test per `DedupeReplyError` case above, and one for valid groups, including a group of three and an empty `{"groups": []}`
  - [x] Representative choice: higher severity wins across runs, a tie goes to run 1, and within one run the earlier finding wins. The "Also raised" lines are in member order and carry title and location

**Commit**: `feat: add dedupe record fields, template, and group merging`

### Task 5: The dedupe call and parity with the measured check (D5, D8)
- [x] `recipes/dedupe.py`:
  - [x] `call_dedupe(*, template, labeled, model, review_call)`, shaped like `comb_call.call_comb`. It sends `{"findings": render_labeled_findings(...)}` with `no_tools=True`, `allowed_tools=[]` and the model's profile, model, effort, alias and `max_output_tokens`. It returns the `ReviewResult` and the parse (groups, or the `DedupeReplyError`). Define `DedupeCall` as its callable type
- [x] Test in `tests/recipes/test_dedupe.py`:
  - [x] `call_dedupe` passes `no_tools=True` and `allowed_tools=[]` (checked with `ScriptedReviewCall`, which binds the real signature)
- [x] Parity with the measured check in `tests/recipes/test_dedupe_parity.py`. The test makes no model call. It reads the checked-in reading set (`user/reference/review-recall-results/20261122-reading/`, `READING`) and the stored replies (`20261129-dedupe/replies/`) in place, the way `test_identity_pins.py` reads `REFERENCE_DIR`, and loads `dedupe_spike.py` by path with `importlib`. Per case:
  - [x] Inputs. Build `slots` the way the script's `main` does, from `READING/map.json` entries with alias `haiku-xhigh` and arm `new`, keyed by run. `case = load_case(READING / "grade" / name, slots[name])`. `case["findings"]` maps each label to the raw finding dict from the reading set, not to a `RecallFinding`. The test converts each dict to the production finding type before rendering, carrying the severity, title, location and description (and filling whatever other fields that type requires): the `A` labels in order are run 1 and the `B` labels are run 2. The script's groups come from `ask(case, tmp_path, "unused", "unused")`, after the case's reply file is copied into `tmp_path`. Assert that the copy exists first, so `ask` never reaches its subprocess
  - [x] For the sample cases `context-forge-210-slice`, `context-forge-240-arch` (two groups of three), `migratory-149-slice` (a group with two run-1 findings) and `squadron-362-design`: `dedupe.yaml`'s `build_prompt({"findings": render_labeled_findings(...)})` equals `prompt_for(case)` byte for byte; `parse_groups` gives the script's groups; and the count after merging equals `score(case, groups)["after"]`
  - [x] The dedupe template's assembled system prompt equals the script's `SYSTEM`
  - [x] D8, for all 43 stored replies. The script wrote a reply only for a case `load_case` did not return `None` for (it returns `None` when a case has no gating findings), so assert each reply's case loads. Then: `verdict_from_findings` over the merged findings equals the verdict over the unmerged findings

**Commit**: `feat: add the dedupe call and its parity test`

### Task 6: Move the runner's stage-run context into its own module
- [x] With no change in behavior, move `_Run` and `_stage` from `recipe_runner.py` into a new `recipes/stage_run.py` as `StageRun` and `stage_result`. The runner imports them. `RecipeReviewCall` stays in `recipe_runner.py`, where tests import it, and `stage_run.py` imports it under `TYPE_CHECKING`, so the two modules do not import each other at runtime. Existing runner tests pass unchanged
  - [x] Note: stage_run.py logs under the runner's logger name, which existing tests filter on

**Commit**: `refactor: move the recipe stage-run context into its own module`

### Task 7: Recipe keys, validation and required stages (D1, D3)
- [x] `ReviewerOptions.repeat: StrictInt = Field(1, ge=1, le=2)`. `true`, `"2"`, 0 and 3 are refused by pydantic, and `load_recipe` already reports the field path
- [x] `Recipe.dedupe: str | None = None`, added to `Recipe.__hash__`
- [x] Add `Recipe.repeats(reviewer) -> int` (from `reviewer_options`, default 1) and the `member_aliases` property (Context Summary)
- [x] `_checks` refusals, each naming the key:
  - [x] `repeat: 2` on any reviewer together with `combs`
  - [x] `dedupe` on a recipe that is not exactly one reviewer with `repeat: 2`
  - [x] An empty `dedupe` string
- [x] `RequiredStage` gains `repeat: int = 1`. `required_stages` yields, per reviewer and per repeat, the review stage followed by its comb chain, then the one DEDUPE stage when `dedupe` is set. Update its docstring and the module docstring
- [x] Tests in `tests/benchmark/recall/test_recipe.py` (loader) and `tests/recipes/test_recipe_options.py`:
  - [x] Each refusal in the design's Functional Requirements (`repeat` of 0, 3, `true` and `"2"`; `repeat: 2` with `combs`; `dedupe` on two reviewers, on one reviewer without `repeat: 2`, and with no reviewer options) fails `load_recipe` with a message naming the key
  - [x] `required_stages` for one reviewer with `repeat: 2` and `dedupe: haiku` gives REVIEW repeat 1, REVIEW repeat 2, then DEDUPE `haiku`
  - [x] `test_single_reviewer_defaults` and `test_fan_out_with_two_stage_comb_expands_per_reviewer` pass unchanged (the default `repeat` is 1)
  - [x] Two recipes that differ only in `dedupe` are not equal and hash differently. `member_aliases` lists the dedupe alias last

### Task 8: `recipe_hash` keys (D9)
- [x] `recipe_hash`: add `"repeat": 2` to a reviewer's `reviewer_options` block only when its `repeat` is 2. Add a top-level `"dedupe"` only when set. Update the comment at `recipe_record.py:104`
- [x] Tests:
  - [x] Every `PINS` entry, `haiku-line-pass` (Task 1) included, is unchanged
  - [x] Recipes that differ only in `repeat` (1 against 2), or only in `dedupe`, hash differently (`tests/recipes/test_recipe_options.py`)

### Task 9: Plan, member checks and isolation include the dedupe alias (D3)
- [x] `recipes/stage_config.py`: add a `DEDUPE_TEMPLATE_NAME = "dedupe"` constant. `planned_stages` gets a DEDUPE branch: `alias_stage_config(alias, builtin_template_hash(DEDUPE_TEMPLATE_NAME), ReviewerOptions(tools=False))`. Review stages pass the reviewer's options as today, so a repeat's config equals the unrepeated reviewer's (D2). `RecipePlan` gains `dedupe_template: ReviewTemplate | None`, loaded only when `dedupe` is set. `plan_recipe` builds `models` from `recipe.member_aliases`. Update the module docstring
- [x] `recipes/model_ref.check_recipe_members`: keep its role-labelled pairs and add `("dedupe", (recipe.dedupe,))` when `dedupe` is set, so the refusal names `dedupe '<alias>'`. It does not use `member_aliases`, which carries no roles. No new refusal in `validate_recipe_review` ("accepted on any review that accepts a recipe")
- [x] `pipeline/classification.py:480`: `members = list(recipe.member_aliases)`
- [x] `pipeline/actions/review_recipe.recipe_isolation_failure`: after the `tools: false` reviewers, check the dedupe alias the same way, with `declaration=f"dedupe: {alias}"`. Both callers (`pipeline/actions/review.py:345`, `cli/commands/review.py:781`) are unchanged
- [x] Pre-run check (design Functional Requirements): `_review_recipe_row` in `pipeline/classification.py` calls `recipe_isolation_failure(recipe, action_type=ActionType.REVIEW, step_name=step.name)` after the recipe resolves. A refusal is appended to `alias_errors` as `ReviewModelError(refusal.error)`, and the row returns `None`, as a bad name does. This also brings the existing `tools: false` reviewer check to the pre-run check, so the shipped `haiku-line-pass` (`haiku` with `tools: false`) is now checked there; `test_default_code_pipelines_pass_the_pre_run_check_with_the_line_pass_recipe` (`tests/pipeline/test_classification.py`) must still pass
- [x] Tests:
  - [x] `tests/recipes/test_stage_config.py`: for `repeat: 2` plus `dedupe: haiku`, `planned_stages` gives 3 configs. The two repeat configs are equal and have the `config_key` of the same reviewer unrepeated. The dedupe config has `tool_use is False` and the dedupe template's hash. `plan_recipe` has `dedupe_template` set and `haiku` in `models`
  - [x] Unknown dedupe alias: refused before any call by `sq review slice` (`tests/cli/test_review_recipe.py`) and by the pre-run check (`tests/pipeline/test_classification.py`), naming `dedupe`
  - [x] Isolation: a dedupe alias whose provider keeps its tools is refused before any call by the review action (follow `test_tools_false_reviewer_on_a_provider_that_keeps_its_tools_is_refused_before_any_call` in `tests/pipeline/actions/test_review_recipe.py`), by `sq review slice`, and by the pre-run check (`tests/pipeline/test_classification.py`)
  - [x] Note: the dedupe alias's isolation refusal reads `dedupe: <alias>`; the pre-run check asserts an isolation refusal always carries error text.

### Task 10: Stage results, labels, completeness and the record (D2, D7)
- [x] `recipes/recipe_outcome.py`:
  - [x] `RecipeStageResult` gains `repeat: int = 1`, `repeat_count: int = 1` and `groups: tuple[tuple[DedupeMember, ...], ...] = ()`. Change `label` per the Context Summary
  - [x] `ReviewerOutcome` gains `repeat` and `repeat_count`, defaulting to 1
  - [x] `RecipeProgress.complete` follows D7: every reviewer that has a review stage has at least one OK review stage, every comb stage is OK, and dedupe stages are not counted. Update the `RecipeOutcome` docstring ("whether every planned stage was ok")
- [x] `recipes/recipe_record._record_stage`: copy `repeat` and `groups` (as lists)
- [x] Tests:
  - [x] Labels: `review rev-a` and the comb label are unchanged; a repeat gives `review rev-a, 2 of 2`; a dedupe stage gives `dedupe haiku`
  - [x] `complete`: one failed repeat out of two is complete; both failed is incomplete; a failed dedupe is complete; a failed reviewer of two different reviewers is incomplete, as today; a failed comb is incomplete, as today
  - [x] New `tests/recipes/test_recipe_record.py` (nothing tests `build_recipe_record` today): it carries `repeat` and `groups`, and the record round-trips
  - [x] Existing runner, merge, action and CLI tests pass unchanged
  - [x] Note: stage-level tests use a `stage()` builder added to tests/recipes/support.py; labels and completeness are in tests/recipes/test_recipe_outcome.py.

### Task 11: Runner: repeats (D2)
- [x] `run_recipe`: per reviewer, `_run_reviewer(run, reviewer, repeat)` for each repeat, with the `RequiredStage` carrying the repeat. The stage and the `ReviewerOutcome` carry `repeat` and `repeat_count`. `RecipeOutcome.reviewers` holds one outcome per repeat
- [x] Tests in `tests/recipes/test_recipe_runner.py` (script `haiku-xhigh` twice):
  - [x] `repeat: 2` with no `dedupe` (D3): stages `review haiku-xhigh, 1 of 2` and `review haiku-xhigh, 2 of 2`, each with its own findings, usage and raw output, and no dedupe call. `merge_recipe` lists both runs' findings. A failed repeat is logged at WARNING
  - [x] A recipe without `repeat` or `dedupe` makes the same calls in the same order as before (existing tests pass unchanged)
  - [x] Note: runner tests use the test alias `rev-a` in place of `haiku-xhigh` (same scripted behavior).

### Task 12: Runner: the dedupe stage (D3, D7)
- [x] `RecipeReviewCall` gains `dedupe_call: DedupeCall | None = None`. `recipe_review_request` sets it to `call_dedupe`. A recipe with `dedupe` run with no `dedupe_call` raises `ValueError` before the first call. Only tests that run a `dedupe` recipe pass `dedupe_call`
- [x] `run_recipe`: after the reviewers, when `dedupe` is set, run the dedupe stage
- [x] Dedupe stage, `run_dedupe_stage` in a new `recipes/dedupe_stage.py`, which uses `StageRun` and `stage_result`. The logic stays in `dedupe.py`:
  - [x] No call, recorded OK with no groups, when fewer than two repeats have an OK review stage, or when the kept findings of both runs number fewer than two
  - [x] Otherwise one call through `StageRun.timed` labeled `dedupe <alias>`, with `plan.dedupe_template` and `plan.models[alias]`
  - [x] `ProviderError` gives `HARNESS_FAILURE` with the error text; a `DedupeReplyError` gives `CONFIG_FAILURE` with its reason. Both go through `StageRun.record`, so the WARNING is logged. Findings pass through unmerged. Any other exception propagates
  - [x] OK: the stage records the labeled findings it was sent and the groups as `DedupeMember`s
- [x] Tests in `tests/recipes/test_recipe_runner.py` (script `haiku-xhigh` twice and the dedupe alias once):
  - [x] Stage order and labels: `review haiku-xhigh, 1 of 2`, `review haiku-xhigh, 2 of 2`, `dedupe haiku`. The dedupe call got `A`/`B` labels and only CONCERN and FAIL findings
  - [x] Each D7 failure: a provider error, and one run per `DedupeReplyError` case (parametrized). Each gives a failed dedupe stage with its reason, a WARNING, all findings unmerged, and `complete` true
  - [x] No call and OK when one repeat fails; no call and OK when fewer than two CONCERN and FAIL findings come back
  - [x] Note: `run_scripted` in tests/recipes/support.py passes `call_dedupe` for a recipe with `dedupe`.

### Task 13: Recipe review result: run names, deduped findings, the stage table (D6, D7, D8)
- [x] `recipes/recipe_merge.py`:
  - [x] Each finding's `Reviewer:` line names the run when `repeat_count > 1` (`Reviewer: haiku-xhigh, run 1`). The not-gating table's Reviewer cell uses the same name
  - [x] With an OK dedupe stage, each group's merged finding (`dedupe.merge_group`) takes the representative's place in the kept order and the other members are left out. Findings in no group, and NOTE/PASS findings, are unchanged. The member lookup goes by (repeat, finding id), because both runs use `F1...`
  - [x] `_counts` gets a DEDUPE branch: `<before> → <after> findings`, or `not merged` when the stage failed
  - [x] Update the module docstring
- [x] Tests in `tests/recipes/test_recipe_merge.py`:
  - [x] A two-run outcome with groups gives each group once with its "Also raised in run" lines, ungrouped findings from both runs, and three stage rows with the dedupe model, cost and counts
  - [x] A failed dedupe lists every finding unmerged and shows the failure line. A review whose findings give PASS stays PASS
  - [x] D8: the verdict of the merged findings equals `verdict_from_findings` over the unmerged findings
  - [x] One failed repeat: the review holds the other run's findings, is complete, and the stage table shows the failed run. Both failed: incomplete, with the existing note
  - [x] Existing merge tests pass unchanged

**Commit**: `feat: run repeated reviewers and merge their duplicate findings`. Tasks 7 to 13 share this commit because a recipe that sets `repeat` or `dedupe` loads from Task 7 on but is not fully run until Task 13

### Task 14: Real-work report columns (D9)
- [x] `benchmark/recall/real_work.py`: add `Merged/review` and `Dedupe failed` after `Undecided/review`:
  - [x] `Merged/review`: the sum of `len(group) - 1` over the groups of OK dedupe stages, averaged over the reviews whose dedupe stage succeeded. It shows `—` when no review in the row has an OK dedupe stage
  - [x] `Dedupe failed`: the number of reviews whose dedupe stage failed. It shows `—` for a row with no dedupe stage
  - [x] `chain_counts` already sums every OK review stage. Confirm that both runs add together and that no comb is paired (repeats have no combs, D1)
- [x] Tests in `tests/benchmark/recall/test_real_work.py`:
  - [x] A row of records with OK dedupe stages gives the mean merged count, `0` failed, and raw/kept as the sum of both runs
  - [x] A record whose dedupe stage failed is counted in `Dedupe failed` and not averaged into `Merged/review`. A row whose every dedupe stage failed shows `—` for `Merged/review`

### Task 15: Case-set benchmark refuses repeat and dedupe recipes (D9)
- [x] `benchmark/recall/recipe_dirs.py`: add `load_benchmark_recipes(refs, repo_root)`. It calls `load_recipes(refs, benchmark_recipe_dirs(repo_root))` and raises `RecallRefusal` for any recipe with a reviewer at `repeat: 2` or with `dedupe`, naming the recipe and the key. The message is a module constant
- [x] Use it at the three call sites `cli/commands/benchmark_recall_run.py:72`, `benchmark_recall_label.py:77` and `benchmark_recall_report.py:36`. All three already catch `RecallRefusal`. `run_real_work_report` loads no recipes and is unchanged
- [x] Tests:
  - [x] `sq benchmark recall run`, `label` and `report --set` each exit 1 with the message for a recipe with `repeat: 2`, and for one with `dedupe`
  - [x] `report --real-work --recipe <name>` on a stored deduped record is not refused
  - [x] Note: the refusal tests live in tests/benchmark/recall/test_repeat_dedupe_refusal.py

**Commit**: `feat: report dedupes and refuse dedupe recipes in the benchmark`

### Task 16: Ship `haiku-xhigh-x2` (D10)
- [x] Add `data/recipes/haiku-xhigh-x2.yaml`, exactly as in D10. Mechanical: `SHIPPED` in `tests/benchmark/recall/test_recipe.py:37` and the "Known recipes" text in `test_recipe_no_longer_shipped_is_refused_at_the_pre_run_check` (`tests/pipeline/test_classification.py`) take the new name
- [x] Tests:
  - [x] The shipped file loads, and `required_stages` gives two `haiku-xhigh` review stages and one `haiku` dedupe stage
  - [x] Interface parity: `sq review slice <n> --model haiku-xhigh-x2` (`tests/cli/test_review_recipe.py`) and a pipeline review step with `review-model: haiku-xhigh-x2` (`tests/pipeline/actions/test_review_recipe.py`), with the same scripted answers, give the same stage labels, the same `## Recipe` rows and the same findings in the review file
  - [x] Note: both parity tests assert against the same expected rows and findings in tests/recipes/x2_support.py

**Commit**: `feat: ship the haiku-xhigh-x2 recipe`

### Task 17: Make `haiku-xhigh-x2` the first design and tasks review (D11)
- [x] In `data/pipelines/P4.yaml`, `P5.yaml`, `P45.yaml`, `P456.yaml` and `P56.yaml`: add the param `first-review-model: haiku-xhigh-x2` beside `review-model`, with a one-line comment (the first review of each document; the loops stay on `review-model`). The `review:` of each `design:`/`tasks:` phase step uses `"{first-review-model}"`. Loop reviews keep `"{review-model}"` and code reviews keep `"{code-review-model}"`. Update the P456/P56 comment that says `review-model` reviews the documents
- [x] `replay/runner.py` `_replay_config`: also pass `-p first-review-model=<reviewer alias>`, so a replay of `P4`/`P5` reviews every round with the reviewer it names. Mechanical: the argv pin in `tests/replay/test_runner.py:194`
- [x] Tests:
  - [x] Reversed by D11: replace `test_document_and_code_reviews_use_separate_params` (P56, P456) in `tests/pipeline/test_builtin_pipelines.py` with one test parametrized over all five pipelines. Over the raw steps: the `review` of a `design`/`tasks` step uses `{first-review-model}` (default `haiku-xhigh-x2`), every non-`code` `review` inside a `loop` uses `{review-model}` (default `haiku-xhigh`), and in `P456` and `P56` the `code` reviews use `{code-review-model}`. Note this under the task
  - [x] `test_builtin_pipeline_validates_and_classifies` and `test_builtin_pipeline_passes_strict_validation` pass for each of the five. The first classifies the recipe default through `_review_recipe_row`
  - [x] Unchanged pipelines (`P2`, `slices-plan`, `tasks-plan`, `P6`, `implement`, `implement-plan`) still declare no `first-review-model`
  - [x] Note: reversed by D11 — `test_document_and_code_reviews_use_separate_params` is replaced by `test_first_review_loop_and_code_reviews_use_separate_params` over all five pipelines in tests/pipeline/test_builtin_pipelines.py
  - [x] Note: this commit also fixes Task 16's pipeline parity test, which saved its review file under the process cwd; it now changes into its own repo and asserts the file is there
**Commit**: `feat: make haiku-xhigh-x2 the first design and tasks review`

### Task 18: Docs and CHANGELOG
- [x] `docs/PIPELINES.md` "Recipe reviews" (lines 301-323): `repeat` and `dedupe` in the recipe keys and the YAML example; the merged finding and its "Also raised in run" line; that a failed dedupe passes findings through; `haiku-xhigh-x2` in the shipped list (line 305); the case-set benchmark refusal; and at line 320, `first-review-model` and which reviews use it
- [x] `docs/PIPELINES.md` built-in pipeline table (lines 989-994): add `first-review-model` to the params of `P4`, `P5`, `P45`, `P456` and `P56`
- [x] `README.md`: the "built-in `P4`" YAML example (line 184) shows `first-review-model` and the design step's review using it, and the `-p review-model=` example (line 175) says it reaches the revise-loop reviews
- [x] `CHANGELOG.md` `## [Unreleased]`, user-facing bullets:
  - [x] Under `### Added`: recipes can set `repeat` and `dedupe`, and `haiku-xhigh-x2` ships
  - [x] Under `### Changed`: in `P4`, `P5`, `P45`, `P456` and `P56`, the first review of a design or task file uses `first-review-model` (default `haiku-xhigh-x2`, `haiku-xhigh` twice with duplicates merged), and `review-model` now covers only the revise-loop reviews. To use one reviewer for every review, set both
- [x] `ruff format`, `ruff check`, `pyright` and the recipe, review, metrology, pipeline, replay and benchmark test suites pass

**Commit**: `docs: describe repeated reviewers and dedupe`

### Task 19: Live review and walkthrough (Integration Requirements)
- [x] Run `sq review slice 438 --model haiku-xhigh-x2 -v`. Confirm three stages in the output, and in the review file the `## Recipe` table with three rows and "Also raised in run" lines under merged findings. If the review finds no duplicates there will be no such lines: say so in the note and do not count it as a failure
- [x] Run `sq benchmark recall report --real-work`. Confirm a `haiku-xhigh-x2` row with `Dedupe failed` 0
- [x] Add one short paragraph to the design's Integration Requirements: the two runs' finding counts, the count after merging, the review cost, and the date. Bump the design's `dateUpdated`
- [x] The review file written for 438 is that slice's first real design review. Commit it with the design update
  - [x] Note: the live review cost $1.62 ($0.78 + $0.84 + $0.005), about 2.5x the per-run cost D10/D11 assume; recorded in the design

If either command fails, get its error text. If the failure is a defect in this slice's code, fix it, re-run the touched tests, and include the fix in this task's commit. For any other failure (provider, quota, environment), write `BLOCKED:` and the error text under this task and stop. Do not retry with another model.

**Commit**: `docs: record the slice 435 live review`
