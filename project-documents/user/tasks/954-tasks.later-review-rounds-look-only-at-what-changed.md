---
docType: tasks
slice: later-review-rounds-look-only-at-what-changed
project: squadron
lld: user/slices/954-slice.later-review-rounds-look-only-at-what-changed.md
dependencies:
- 305-findings-addressed-gate
- 437-line-pass-pair-as-the-code-gate
- 952-review-loops-stop-when-they-are-not-converging
- 955-review-precision-from-what-happened-to-each-finding
projectState: 0.25.14 released; slice 954 design at revision 2; no 954 code exists
dateCreated: 20261215
dateUpdated: 20261215
status: not_started
turns: 107
promptTokens: 12655706
cachedTokens: 12404618
cacheWriteTokens: 250912
completionTokens: 84186
durationSeconds: 738.6
costUsd: 6.172999
usageRounds: 3
pricedRounds: 3
usageByModel:
  claude-opus-5-5:
    rounds: 3
    costUsd: 6.172999400000002
    completionTokens: 84186
revision_number: 2
---

# Tasks: Later Review Rounds Look Only at What Changed

## Context Summary
- The code reviews of `P6`, `P56` and `P456` gain four changes: (1) a finding outside the lines the change added or changed is listed in an "Outside the change" table and does not gate; (2) from the second review on, the reviewer is sent only what the last revise changed; (3) a later review gets the earlier findings, carries the ones still open (slice 305's screens and judge decide) and must not raise them again; (4) the `code` template asks for every place a defect occurs, located at the changed line that causes it, and ships only if recall does not drop (D9).
- All decisions are in the slice design (the `lld` above). A task that implements a decision cites it (D1–D10); read that part first. The design governs where this file is brief.
- Order: the cell-helper move; the changed-line ranges; change 1 (rule, model, file, JSON, terminal, `round_scope` key, wiring, pipeline files); `review_range_end`; the pieces of change 3 (finding fields, pure rules, prompt, judge parameters, usage sum); the later-round path and its wiring; the outcome report; docs; change 4, the walkthrough, then the measurement that decides whether change 4 ships.
- Out of scope (design § Technical Scope): document review loops (D10), the `implement`, `implement-plan` and `fix-reviewed` pipelines, review models and recipe definitions, `on_not_converging`, a flag for change 1.
- Next: slice 956 (plan entry added 20261214). Phase 6 runs on branch `954-slice.later-review-rounds-look-only-at-what-changed`, forked from the target (`cf config get git.integration_branch`, or `main` if empty).

### Rules for every task
- Use `.venv/bin/` tools. Before each commit of code: `ruff format`, `ruff check`, `pyright` (zero errors project-wide), and the tests for the touched area.
- **Existing tests.** Mechanical updates (a moved or renamed name, a changed signature, a pinned set, count, dict or text) are made in the task that makes the change. A test changes what it asserts only where a named design decision reverses the behavior it pins; note each such test under the task. Tests named below are examples, not the whole list.
- Tests make no model call: inject the reviewer (`run_review_with_profile`) and the judge (`judge_residue_core`) as the existing tests in `tests/pipeline/actions/test_review_action.py`, `test_review_recipe.py` and `tests/pipeline/test_findings_addressed_judge.py` do. Git behavior is tested against real repositories in `tmp_path`.
- Every git call made from async code runs through `asyncio.to_thread`.
- `review/rounds/` imports nothing from `pipeline/` (as `review/addressed/` does not), and `review/rounds/__init__.py` stays empty so importing a submodule never pulls in the others.
- Severity in a finding dict is lowercase (`"concern"`); compare through `Severity`, never a string literal.
- Source paths are relative to `src/squadron/`, test paths to the repository root.

---

## Part A — Change 1: findings outside the change do not gate

### Task 1: Move the table-cell helpers (component table) — Effort 1
- [x] New `review/table_cells.py` holding what `recipes/recipe_merge.py` uses to render escaped tables: `_cell`, `_table`, `_ESCAPED_CELL_CHARS` and `_NO_VALUE`, made public (`cell`, `table`, `ESCAPED_CELL_CHARS`, `NO_VALUE`) with their docstrings
- [x] `recipe_merge.py` imports them; its other uses of `_NO_VALUE` (model, cost and reason cells) use `NO_VALUE`
- [x] Success: `tests/recipes/test_recipe_merge.py` and `tests/pipeline/actions/test_review_recipe.py` pass unchanged (the rendered tables are byte-identical)

**Commit**: `refactor: move review table cell helpers to review/table_cells`

### Task 2: Test fixture — a real git repository with every hunk shape — Effort 2
- [x] New `tests/review/rounds/__init__.py` and `tests/review/rounds/git_repo.py`: a helper that builds a repository in `tmp_path` and returns it with the two shas of a range. The second commit holds: lines added in the middle of a file (hunk at 40–44 of `src/a.py`), a pure deletion leaving new-side position 50, a new file, a rename with an edit, a binary file, an edited `.yaml` file, and an untouched `src/untouched.py` that exists in both commits
- [x] A smoke test asserting the helper's repository has those paths and that `git diff -U0` over its range is non-empty

**Commit**: `test: add a git fixture with every hunk shape for changed-line tests`

### Task 3: Changed-line ranges (D1) — Effort 2
- [x] New package `review/rounds/` (empty `__init__.py`). New `review/rounds/changed_lines.py`:
  - [x] `CHANGED_LINES_MARGIN = 3`, with a comment saying it is the context git shows around a hunk (D1)
  - [x] `ChangedLines` (frozen): the paths the unfiltered diff lists, and per path the new-side line ranges
  - [x] `parse_hunk_headers(diff_text) -> dict[str, list[tuple[int, int]]]`, pure: reads `+++ b/<path>` and `@@ -a,b +c,d @@` (count defaults to 1). Count 0 (pure deletion) gives the range `(c, c + 1)`. Parse leniently (spacing, missing counts, a `\ No newline` line)
  - [x] `compute_changed_lines(diff_range, cwd, exclude=()) -> ChangedLines | None`: `git diff -U0 --no-ext-diff --no-color --src-prefix=a/ --dst-prefix=b/ <range>` and `git diff --name-only <range>`, through `review.git_utils.run_git`, so user diff settings cannot change what is parsed. `exclude` adds `-- . :!<path>` pathspecs; the whole range passes none (D1), a round range passes the reviews directory (D5, Task 14). A listed path with no hunk (binary, mode-only) counts as wholly changed. `None` when either call returns `None` from `run_git` (git did not run or timed out) or a non-zero `returncode` (git refused, e.g. a bad ref), as `git_utils._changed_paths` checks
  - [x] `round_exclusions() -> tuple[str, ...]`: `(str(persistence.REVIEWS_DIR),)`, a pathspec relative to the `cwd` git runs in. It names the directory a pipeline review saves into once Task 14 makes `_save_part` save under `context.cwd` (`resolve_reviews_dir` chooses only `sq review pr`'s directory). Every round measurement (Tasks 4, 14 and 15) takes its exclusion from here
  - [x] `range_end(diff_range) -> str | None`, pure: the right-hand ref of `a..b` or `a...b`; `None` for a range with no `..`
- [x] Tests in `tests/review/rounds/test_changed_lines.py`, on Task 2's repository (real `git diff -U0` output): middle hunk, pure deletion at 50 → `(50, 51)`, new file covers every line, rename lists the new path, binary listed with no hunk, `.yaml` file present although a template would exclude it; the same ranges with `diff.noprefix=true` and `color.ui=always` set in the fixture repository; an excluded path is absent; `parse_hunk_headers` on a header without counts; git failure (bad ref) → `None`; `range_end` for two-dot, three-dot and a bare ref

### Task 4: The gating rule and the model fields (D1, D2, D5 reasons) — Effort 3
- [x] Extract the suffix comparison inside `review/addressed/verification.py::diff_touches` into `paths_match(a, b)` in the same module; `diff_touches` uses it. Its tests pass unchanged
- [x] Move `merged_verdict` from `recipes/recipe_merge.py` to `review/parsers.py`, beside `verdict_from_findings` (`review/` never imports `recipes/`); `recipe_merge` imports it
- [x] New `review/rounds/gating_scope.py`:
  - [x] `OutsideReason` (StrEnum): `pre-existing`, `earlier-code`
  - [x] `OutsideFinding` (frozen): the `ReviewFinding` and its `OutsideReason`; `OutsideChange` (frozen): the list of `OutsideFinding` and `verdict_before: Verdict | None` (set only when the move lowered the verdict, for the section's first line)
  - [x] `outside_reason(finding, whole, round, *, exists) -> OutsideReason | None`, pure. `exists` is a path predicate, injected so the rule touches no disk. D1's order exactly: NOTE and PASS are not classified; then every "keeps gating" condition; then the two "outside" conditions, matching paths with `paths_match`; a span widened by `CHANGED_LINES_MARGIN` on both sides. Outside `whole` → `pre-existing`; else, when `round` is given and the finding is outside it by the same rule → `earlier-code`
  - [x] `apply_gating_scope(result, whole_range, cwd, round_range=None) -> None`, the one entry point (D2): computes the whole range's changed lines with no exclusion (D1) and, when `round_range` is given, the round range's with `round_exclusions()`; moves findings from `result.findings` into `result.outside_change`, removes a moved finding's entry from `result.recipe.finding_reviewers` (`dataclasses.replace` on the frozen `RecipeReviewInfo`; `not_gating` and `stage_section` unchanged), and applies D2's verdict rule through `merged_verdict` with `complete` taken from `result.recipe` (true for a single-model review), so an incomplete recipe never passes: it becomes UNKNOWN or FAIL, as `merged_verdict` rules today. This uses `merged_verdict` where design D2 names `verdict_from_findings`; note it under the task. `stated_verdict` is never written; UNKNOWN and IMPOSED verdicts never change. When `compute_changed_lines` returns `None`: nothing moves, one WARNING naming the git command
- [x] `review/models.py`: `ReviewResult.outside_change: OutsideChange | None = None` (annotation imported under `TYPE_CHECKING`, so `models.py` does not import `review/rounds/` at run time). Rewrite the `location_verified` comment: the field is now read by the gating rule (954 D1) and is on `StructuredFinding`
- [x] Tests in `tests/review/rounds/test_gating_scope.py`, as pure functions: every D1 line of the design's Test Cases (`src/a.py:42`, `:47`, `:48`, `:38-41`, `src/untouched.py:10`, `src/untouched.py#func`, past-the-end `location_verified` false, `src/a.py#func`, missing file, `unverified`, `location_verified` `None`, suffix match `a.py:42`, the changed `.yaml` file, the pure deletion at 50 and 51, the new file, the NOTE finding), the `earlier-code` reason; `apply_gating_scope` on Task 2's repository: FAIL stated with one FAIL moved and one CONCERN left → CONCERNS, DERIVED, `stated_verdict` still `None`, `verdict_before` FAIL; a #408 `stated_verdict` unchanged; IMPOSED FAIL with every finding moved stays FAIL; recipe result with one of three moved → two `finding_reviewers`; an incomplete recipe whose only finding moves → UNKNOWN, never PASS; git failure → nothing moved and the WARNING (`caplog`)
- Decided: `apply_gating_scope` uses `merged_verdict` (design D2 names `verdict_from_findings`) and rewrites verdict and `verdict_source` only when the verdict actually changes, so an unchanged FAIL keeps its STATED source.

### Task 5: The review file, JSON and terminal (D2) — Effort 3
- [x] New `review/rounds/sections.py` (rendering kept out of `persistence.py`, which is over 1200 lines): `outside_change_section(outside) -> list[str]`: `## Outside the change`, the `Verdict before these findings were moved: <V>.` line when `verdict_before` is set, then one table (Reason, Severity, Category, Location, Title) rendered with `review/table_cells.py`
- [x] `review/persistence.py`:
  - [x] Write the section before `## Findings` (after a recipe's stage section) when `outside_change` has findings
  - [x] `NO_GATING_FINDINGS_LINE` ends `(listed above).`; the "No gating findings" branch fires when `findings` is empty and the recipe's `not_gating` plus the outside count is above zero, for a single-model review too, with that sum
- [x] `ReviewResult.to_dict()` gains `outside_change`: a list of finding objects (the same keys as `findings`) each with `reason`; `[]` when nothing moved. No other key changes
- [x] `cli/commands/review.py::_display_terminal`: prints the "Outside the change" table when present, before the early return for a result with no findings, with every cell passed as Rich `Text` as the finding text is; and prints the "No gating findings" line where it now prints "No specific findings." in the same case the writer uses. One predicate decides that case for both (put it beside `NO_GATING_FINDINGS_LINE`)
- [x] Tests: the saved file with a moved finding (section order, the verdict-before line, a title containing `|` and `### [FAIL] ` stays one row and `parse_review_output` on the saved file finds no extra finding); single-model review with every finding moved → the line with the count, not "No specific findings."; same for the terminal output, which also prints the table, with a title containing `[red]` shown literally; `to_dict()["outside_change"]`; recipe tables still pass (`NO_GATING_FINDINGS_LINE` is referenced by constant in `tests/review/test_persistence.py`, `tests/recipes/test_recipe_merge.py` and `tests/pipeline/actions/test_review_recipe.py`)

**Commit**: `feat: list code findings outside the change apart from the gating findings`

### Task 6: The `round_scope` key and its refusals (D4) — Effort 2
- [x] New `review/rounds/scope.py` (leaf module): `RoundScope` (StrEnum) `whole`, `changes`; `ROUND_SCOPE_KEY = "round_scope"`
- [x] `pipeline/steps/review.py`: `round_scope` in `_KNOWN_KEYS`; `validate` refuses a value outside `RoundScope`, naming the step and the key; `expand()` copies it into the review action's params
- [x] `pipeline/steps/phase.py`: the embedded `review:` dict's `round_scope` is validated the same way and copied into the review action's params. One validation helper serves both step types
- [x] `pipeline/steps/loop.py`: beside `_validate_findings_addressed_gates`, a load-time refusal when the loop body has a `findings-addressed` gate and any body review step, or any body phase step's `review:`, sets `round_scope: changes`
- [x] Tests: the key in the expanded params for a review step and for a phase step's `review:`; an invalid value refused; the loop refusal (`tests/pipeline/test_loop_validation.py` is the pattern); a review without the key expands exactly as before

### Task 7: Wire change 1 into the review paths (D2, D3) — Effort 3
- [x] New `pipeline/actions/review_rounds.py` (filled out in Part C): `round_scope_of(params) -> RoundScope` (default `whole`) and `RoundScopeError`. `ReviewAction.execute` adds `RoundScopeError` to the exceptions it reports with a WARNING
- [x] `ReviewAction._review`: with `round_scope: changes` and no `diff` in the part inputs, raise `RoundScopeError` naming the step and the key, before any model call
- [x] `ReviewAction._run_part`: with `round_scope: changes`, `apply_gating_scope(result, inputs["diff"], cwd)` runs off-thread after the call and before `_enforce_verdict`. `_run_recipe_part`'s `save` callback runs it first, before `_save_part`, so the saved file, the recipe record and `to_action_result` see the moved result. Nothing changes without the key
- [x] `cli/commands/review.py` and `review_recipe.py`: a code review with a `diff` input always applies the rule (D3). One predicate (template is `BuiltinReviewTemplate.CODE` and the inputs have `diff`) decides. In `_run_review_command`, the single-model branch calls `apply_gating_scope` before `display_result`; on the recipe branch, `run_recipe_cli`'s `save` calls it before `persist.run`, with `review.template` and `review.inputs["diff"]`
- [x] Tests: pipeline single-model and recipe reviews with the key → the finding moved, verdict lowered, the recipe step succeeds with two `finding_reviewers` and the saved file shows the lowered verdict; without the key → nothing moved and no `review_range_end`; `round_scope: changes` with no `diff` → step fails, no reviewer call; `sq review code --diff` (single-model and recipe, injected) → moved finding and the table; `--files` → nothing moved, no table

### Task 8: Turn it on in `P6`, `P56` and `P456` (D3, D4) — Effort 1
- [x] Add `round_scope: changes` to the implement step's `review:` and to the code loop's review step in `data/pipelines/P6.yaml`, `P56.yaml` and `P456.yaml`. No other pipeline file changes; the document reviews of `P56` and `P456` stay without it
- [x] Tests: the three pipelines load and their two code reviews carry the key in the expanded params (`tests/pipeline/test_builtin_pipelines.py`); `build_review_revise_definition(CODE)` loads and its standalone review and loop review both carry it (`tests/pipeline/test_review_revise.py`)
- Decided: `test_single_slice_code_pipelines_match_the_batch_body` pins that P6, P56 and P456 equal implement-plan's body; it now ignores `round_scope` (design D3 makes them differ there by design).

**Commit**: `feat: findings outside the change do not gate the P6, P56 and P456 code reviews`

---

## Part B — Pieces of the later round

### Task 9: Stamp `review_range_end` (D5) — Effort 2
- [x] `review_rounds.py`: `stamp_range_end(metadata, diff_range, cwd) -> None`: `range_end`, then `git rev-parse` of it; writes `metadata["review_range_end"]` (key defined once as a constant). When there is no end or `rev-parse` fails: nothing stamped, one WARNING
- [x] `ReviewAction` stamps it, off-thread, on the part result of every review with `round_scope: changes` (single-model and recipe)
- [x] Tests: a commit range stamps a commit sha; a range ending at a working-tree snapshot (#395, `resolve_slice_diff_range` on a dirty branch) stamps a tree sha; `rev-parse` failure → WARNING, review succeeds, nothing stamped

**Commit**: `feat: record where each scoped code review's diff range ends`

### Task 10: Carried-finding fields, the tag line and its parse (D7) — Effort 2
- [x] `review/models.py`: `ReviewFinding.carried_from: int | None = None`; `StructuredFinding` gains `description` and `carried_from`, filled by `structured_findings`. `to_dict()` and the frontmatter `findings:` block do not gain them
- [x] Carried findings stay in the frontmatter `findings:` block, because the verdict there rests on them. `metrology/review_ingest.py` records each review file's block, so there a carried finding counts once per round file, as a finding a fresh reviewer raises again counts today; D8's count-once rule is for `sq stats outcomes`. No ingest change
- [x] Every finding dict now has both keys. Update the exact-dict assertion in `tests/pipeline/actions/test_review_action_single_file.py` and any other exact finding-dict pin (mechanical)
- [x] `review/persistence.py`: a finding with `carried_from` gets the line `carried-from: <round>` directly under its heading. The writer emits no `category:` or `location:` line today, so the design's "after `location:`" becomes "first line of the body"; note this under the task
- [x] `review/parsers.py`: reads `carried-from:` as it reads `conflicts-with:` and strips it from the body; a non-integer value is ignored with a WARNING
- [x] Tests: a saved file with a carried finding parses back with `carried_from`; a finding without the tag reads `None`; a malformed value

### Task 11: Pure later-round rules (D6, D7) — Effort 3
- [x] Make `review/addressed/judge.py::_one_line` public (`one_line`). Move `_match_key` from `pipeline/actions/findings_addressed/screens.py` to `review/addressed/screens.py` as `match_key` (it reads only `FindingRecord` and `UNVERIFIED_LOCATION`); `screen_exact_match` imports it from there. Update callers and tests (mechanical). `review/rounds/` still imports nothing from `pipeline/`
- [x] `review/addressed/models.py`: `records_from_dicts(dicts) -> list[FindingRecord]`, the loop `read_findings` runs over `ActionResult.findings`, extracted so `read_findings` calls it. A `ReviewResult`'s findings become records through it, from `[sf.__dict__ for sf in result.structured_findings]`, the dicts `_finding_dicts` builds; a record's `finding_id` `F00n` is position n of `result.findings`
- [x] New `review/rounds/earlier.py`, pure:
  - [x] `EarlierFinding` (frozen): id in the earlier review, severity, location, title, `open: bool`, the deciding `SettlingScreen` or `None`, note
  - [x] `is_open(outcome, record, new_gating_ids) -> bool`: D6's status table; a finding with no outcome is open, and `addressed` on a record whose location is `unverified` stays open, since `verify_outcomes` cannot check it (D6: only a verified `addressed` closes; note this under the task)
  - [x] `repeat_ids(new_records, earlier_records, exact_match_outcomes) -> set[str]`: the ids of the new records whose `match_key` equals that of an earlier record the exact-match screen settled
  - [x] `carried_finding(finding_dict, earlier_round) -> ReviewFinding`: severity enum from the lowercase dict value, title from `summary`, description, category, location; `carried_from` is the dict's own value when set, else `earlier_round`
  - [x] `compose(carried, carried_reviewers, new) -> (findings, reviewers)`: carried first in the earlier order, then new; reviewers in the same order
  - [x] `render_earlier_findings(records) -> str`: one line each (severity, location, title) collapsed with `one_line`
- [x] Tests (pure): `records_from_dicts` on a `ReviewResult`'s structured findings; each status-table row; a missing status; a repeat found by `match_key`; a finding carried twice keeps `carried_from` 0; carried reviewers in order; a title with newlines renders on one line
- Decided: only a verified `addressed` closes a finding; `addressed` on an `unverified` location or a malformed record stays open (`verify_outcomes` cannot check it). `compose` takes optional `new_reviewers` so the reviewer list stays aligned with the findings.

### Task 12: The round instructions in the prompt (D5) — Effort 1
- [x] `data/templates/code.yaml`: optional input `earlier_findings`
- [x] `review/builders/code.py`: when `earlier_findings` is present, D5's two round-instruction paragraphs replace the "Run `git diff` ..." sentence in both of its branches (with and without `diff_exclude_patterns`), followed by the earlier findings in a labelled fence sized by `_fence_for`. Without it the prompt is unchanged
- [x] Tests: with the input, with and without `diff_exclude_patterns` → both paragraphs, the fenced findings, no `git diff`; without it → equal to today's prompt. `tests/review/test_builtin_code.py` holds the builder tests; its `test_optional_inputs` pin gains the input (mechanical)

### Task 13: `judge_residue` parameters and the usage sum (D6) — Effort 2
- [x] `pipeline/actions/findings_addressed/judge.py::judge_residue` gains keyword-only `model: str | None = None` and `action_type: str = ActionType.GATE`. With `model`, `_resolve_model` resolves that alias alone (`resolve_full(model)`), ahead of the cascade, so `sq run -m` cannot pick the judge; the profile is the resolved alias's own, else SDK, and `context.params["profile"]` (the review step's) is not read. The usage record is captured under `action_type`
- [x] `pipeline/usage_capture.py`: `combine_usage(first, second) -> UsageRecord`, pure: tokens, turns and duration summed; cost summed, and when one side is unpriced the priced side's cost with a WARNING, as `recipe_usage_record` treats an unpriced stage; model, alias, profile and effort from `first`; `partial` when either is
- [x] Tests: the existing `judge_residue` tests pass unchanged; `model` given with `-m` set → the judge resolves the given alias; `model` given with a `profile` param set → the alias's profile; usage captured under the review action type; `combine_usage` sums, an unpriced side, `partial`

**Commit**: `feat: add the pieces later code review rounds are built from`

---

## Part C — Change 2 and 3: the later round

### Task 14: Resolve the round (D4, D5 steps 1–2) — Effort 3
- [x] Rename `review/git_utils.py::_changed_paths` to `changed_paths` (public); update its two callers and every reference in `tests/review/test_git_utils.py`: the import, the direct calls and the `patch(...)` targets (mechanical)
- [x] `review_rounds.py`: `RoundPlan` (frozen): first or later; whole range; for a later round the earlier review's `ActionResult`, its end sha, this review's end sha, the round range and the round's reviewable files
- [x] `resolve_round(context, template, inputs) -> RoundPlan`: D4's four conditions in order (iteration ≥ 1; `latest_review(list(context.prior_outputs.values()))` whose `metadata["template"]` is this template; it has `review_range_end`; that sha resolves). Any failed condition at iteration ≥ 1 → first round and one WARNING naming the condition. This end: `range_end` of the whole range through `git rev-parse`
- [x] `ReviewAction._save_part`'s slice branch passes `reviews_dir=Path(context.cwd) / REVIEWS_DIR`, as its other branch does, so a review file lands where `round_exclusions()` points whatever the process working directory. Tests that saved under the process directory with a different `context.cwd` are updated (mechanical)
- [x] Reviewable files: `changed_paths(round_range, cwd, [*round_exclusions(), *template.diff_exclude_patterns])`. The template's list is the source, as `review_client` uses it; a pipeline step's inputs do not carry `diff_exclude_patterns`. The first-review guards are unchanged. `None` → WARNING and `EmptyScopeError(case=EmptyScopeCase.UNCOMPUTABLE)`, which `execute` already reports
- [x] Tests (direct calls, nothing wired yet): iteration 1 with no earlier metadata → first round, WARNING; an end that no longer resolves → first round, WARNING; earlier end a tree sha → the round range works; `git diff --name-only` failing → `EmptyScopeError` and the WARNING

**Commit**: `feat: resolve a later code review round's diff range`

### Task 15: The open check (D6) — Effort 3
- [x] `review_rounds.py`: `open_check(context, plan, new_gating, *, judge_model) -> OpenCheck`, where `new_gating` is the records (`records_from_dicts`) of the findings still gating after `apply_gating_scope`, and `OpenCheck` holds one `EarlierFinding` per earlier finding checked, the ids of new findings to drop as repeats, and the judge's usage record or `None`
- [x] The earlier findings are the earlier review's CONCERN and FAIL findings (`read_findings`, `concern_plus`). `compute_diff_since(<earlier end>, cwd=cwd, paths=[".", *(f":!{p}" for p in round_exclusions())])`; a git failure leaves all open with a WARNING; empty diff → `screen_byte_identical`, no model call; then `screen_exact_match` and `repeat_ids`; the residue, against the new gating records without the repeats, to `judge_residue(..., model=judge_model, action_type=ActionType.REVIEW)` and `verify_outcomes`; `is_open` decides each. A failed leg (provider error, timeout, unreadable output) leaves the residue open with one WARNING
- [x] Tests on `tmp_path` repositories with an injected judge: an empty round diff → all open, no judge call; a repeat → its id returned, the earlier finding open; `addressed` on a file the round did not touch → disputed, open; `moved` to a successor that is not among the new gating records (moved outside as `earlier-code`) → open; judge provider error and judge timeout (`review.call_timeout_s`) → residue open, WARNING; every finding `addressed` on touched files → all closed; `addressed` on an `unverified` location → open; `compute_diff_since` failing (a bad earlier end, reported through `RoundDiff.failed_command`, which does not raise) → all open, the WARNING, no judge call
- Decided: `open_check` and `OpenCheck` live in `pipeline/actions/review_open_check.py`, not `review_rounds.py`, to keep both files near 300 lines. A failed `compute_diff_since` or an empty round diff makes no judge call; every earlier finding is open.

### Task 16: Compose, render and the no-reviewer result (D5 steps 5–6, D7) — Effort 3
- [x] `review/models.py`: `ReviewResult.earlier_findings: list[EarlierFinding] | None = None` (annotation under `TYPE_CHECKING`)
- [x] `review_rounds.py`: `finish_later_round(context, plan, result, *, judge_model) -> UsageRecord | None`, mutating `result`: clears `carried_from` on every finding the reviewer returned (a reviewer's text never marks a finding carried); `apply_gating_scope(result, plan.whole_range, cwd, round_range=plan.round_range)`; `open_check`; drops the repeats from `result.findings`; composes with `compose`, carried findings rebuilt by `carried_finding` with `earlier_round = context.iteration - 1` (the earlier review is the previous iteration's, or the implement step's at iteration 1), and for a recipe `finding_reviewers` replaced with the carried reviewers then the new ones; verdict `merged_verdict` with `complete` from `result.recipe` (true for a single-model review), source DERIVED; sets `result.earlier_findings`; returns the judge's usage record
- [x] `review_rounds.py`: `no_reviewer_result(template_name, inputs, recipe_name) -> ReviewResult` for a round with no reviewable file; its `raw_output` is the constant `NO_REVIEWER_CALLED_LINE` ("No reviewer was called: the round changed no reviewable file."). With a recipe name it has a `RecipeReviewInfo` with that name, `complete=True` and an empty `stage_section`; `finish_later_round` fills its `finding_reviewers`
- [x] `review/rounds/sections.py` and `persistence.py`: the `## Earlier findings` section before "Outside the change", opening with the line `Round diff: <earlier end>..<this end>.` (the round's recorded input), then the table (D7 columns, cells escaped); the `**Earlier findings:** carried N, new M, closed K` line under `**Verdict:**`; `NO_REVIEWER_CALLED_LINE` under the summary when it is the raw output
- [x] Tests with an injected judge: every earlier finding closed and no new finding → PASS; the same for an incomplete recipe → UNKNOWN; a repeat → one carried finding, no duplicate; a carried finding whose first line is outside the round's lines, and one outside the whole range → still in `findings`, gating; a reviewer-written `carried-from:` on a new finding is cleared; the saved file's section order, its `Round diff:` line and the summary line with its three counts; a carried title with `|` and `### [FAIL] ` → one table row, nothing parsed from the saved file; `no_reviewer_result` for a recipe → `open_outcomes` finds reviewers on every carried finding
- Decided: `finish_later_round`, `no_reviewer_result` and their helpers live in `pipeline/actions/review_round_finish.py` (`review_rounds.py` would pass 300 lines); `NO_REVIEWER_CALLED_LINE` lives in `review/rounds/sections.py` so `persistence.py` can import it without `pipeline/`. The `Round diff:` line reads the result's recorded `diff` input.

**Commit**: `feat: decide which earlier code review findings stay open`

### Task 17: Wire the later round into both review paths (D5, D6) — Effort 3
- [x] `ReviewAction._review` calls `resolve_round` for a `round_scope: changes` review after the part inputs are validated and before `_classify_recipe`. For a later round, `_resolve_rules` skips `assert_reviewable_scope` and takes the round's files as `changed_files` and rule paths; the part's `diff` becomes the round range and `earlier_findings` is set from `render_earlier_findings`. First rounds keep every existing guard
- [x] `judge_model` is the `judge.findings-addressed` template's model (`get_template(JUDGE_TEMPLATE_NAME).model`)
- [x] Single-model path (`_run_part`): for a later round, `finish_later_round` replaces Task 7's `apply_gating_scope` call; the step's usage record is `combine_usage(reviewer record, judge record)`
- [x] Recipe path: `finish_later_round` runs in the `save` callback before `_save_part`, so the saved file and the recipe record's verdict are the composed ones. The judge record is held from the callback and combined with the stamped recipe record (`UsageRecord.from_dict`) after `run_recipe_part` returns
- [x] `review_range_end` is stamped on later rounds too, so the next round finds it
- [x] Tests through `ReviewAction`, single-model and recipe: the injected reviewer receives `diff` equal to `<earlier end>..<this end>` and an `earlier_findings` input; a reviewer call and a judge call → one usage record that is their sum, and the run's spend counts both; the judge called with the template's model while `sq run -m` names another; recipe later round with one carried and one new finding → two `finding_reviewers`, the carried one from the earlier result, step succeeds; a round's `revision_number: 1` file has the "Earlier findings" table; `git diff --name-only` failing → step fails, no reviewer call; a first review of an empty range is refused as today

- Decided: `apply_scope_to_result` and `stamp_range_end_off_thread` now take the range string, so a later round stamps the whole range, not the round range; `ReviewAction._finish_scoped` and `_stamp_range_end` serve both paths. Tests: `test_review_round_later.py` (single model) and the end of `test_review_recipe.py` (recipe).

### Task 18: A round with no reviewable file (D5 step 6) — Effort 2
- [x] In `ReviewAction._review`, directly after `_classify_recipe` and `_alias_model` (which name the recipe and the model metadata `_part_result` writes) and before the tool-isolation refusals and `_resolve_rules`, a later round with no reviewable file runs no reviewer and no recipe: `no_reviewer_result` goes through `finish_later_round`, `_save_part` and `_part_result`, with the judge's record alone stamped (none when no judge call), `review_range_end` stamped with this end (Task 9's `stamp_range_end`), and then `_folded`
- [x] Tests through `ReviewAction`, single-model and recipe: no changed file → no reviewer call, no judge call, every earlier finding open, verdict from them; only excluded files changed → no reviewer call, the judge asked; only the earlier review's file changed → no calls, a review file saved, `review_range_end` stamped, and the next round runs as a later round

- Decided: `_unreviewed_round` builds its settings with `RulesSource.NONE` and no rules, because nothing resolved them before the branch; the recipe test notes that its fixture's uncommitted recipe file is a working-tree change, so the judge is asked there.

### Task 19: Executor tests for resume and `--max` (D4) — Effort 2
- [x] Following `tests/pipeline/test_convergence_resume.py` and `test_findings_addressed_e2e.py`: a run paused in the loop and resumed runs its next review as a later review, reading `review_range_end` from run state; the `--max` definition from `P6` runs its standalone review as a first review with change 1 applied and its loop review as a later review, and exits by the verdict when the round changed only the earlier review file

- Decided: `tests/pipeline/test_later_round_executor.py` runs the real `ReviewAction`, loop, run state and git, with the reviewer, judge and revise faked. A review step takes `diff` from the run's params, so the resume test passes it there. A loop paused at round 1 and resumed redoes that round, so its earlier review is the pre-loop one (`_seed_resume_outputs`); the test pauses at round 2 to read the loop review's `review_range_end` back from run state. P6 accepts a CONCERNS review at its last round, so the carried-finding run completes.

### Task 20: Label carried findings for the reviser (D7) — Effort 1
- [x] `pipeline/actions/dispatch.py::_findings_block`: a finding with `carried_from` set gets "(carried: still open after the last round)" in its text; numbering is unchanged
- [x] Test: one carried and one new finding → numbered 1 and 2, the carried one labelled, and the outcome-answer instruction uses the same numbers

**Commit**: `feat: later code review rounds review only what the last revise changed`

---

## Part D — Outcomes, docs

### Task 21: Carried findings in the outcome record and report (D8) — Effort 2
- [x] `metrology/review_outcome_models.py`: `OutcomeFinding.carried: bool = False`. `pipeline/actions/review_outcomes.py::_outcome_finding` sets it from the dict's `carried_from`
- [x] `stats/outcome_report.py`: the heading line's finding and answered-after-the-run counts and the three existing tables leave carried findings out; one more table, "Carried findings", by recipe, with the same columns, counting the carried records
- [x] Tests: a record without the field reads as not carried; a run with one finding raised in round 0, carried, and answered `fixed` in round 1 → the heading counts one finding, one count in the existing tables with round 0's answer, and one `fixed` in "Carried findings"

- Decided: the "Carried findings" table is printed only when a carried finding exists, so a report with none is unchanged. A carried finding's own record counts only there; the round that raised it keeps its answer in the three tables.

**Commit**: `feat: report carried review findings in their own outcomes table`

### Task 22: Docs and CHANGELOG — Effort 1
- [x] `docs/PIPELINES.md` § `review`: `round_scope` (values, where the shipped pipelines set it, the two refusals, what a later round is sent and how its verdict is decided), the "Outside the change" and "Earlier findings" sections, and the `carried-from:` line; the "Not gating" text there names the new line ending
- [x] CHANGELOG `[Unreleased]`: one entry for changes 1–3 from the user's point of view
- [x] Success: every path, key and section name in the docs matches the code

**Commit**: `docs: describe round_scope and the outside-the-change and earlier-findings sections`

---

## Part E — Change 4, verification, and the measurement (D9)

### Task 23: The template paragraph — Effort 1
- [x] `data/templates/code.yaml` system prompt gains D9's paragraph (both points). Nothing else in this commit
- [x] Update any test that pins the `code` system prompt text (mechanical)

- Decision: no test pinned the `code` prompt text (tests/review, benchmark, metrology, tools, recipes and the review action tests pass unchanged). The paragraph sits after the multi-file `location:` paragraph. This commit is the one Task 27 reverts if recall drops.

**Commit**: `feat: ask code reviewers to name every place a defect occurs`

### Task 24: Walkthrough and final checks — Effort 3
- [x] Walkthrough 1 from the slice checkout: `.venv/bin/sq review code --commit <sha> -v` on a commit that changes a few lines of a large file; then with `--json`, check `outside_change`; no row's lines fall within 3 lines of a hunk of `git diff -U0 <sha>^ <sha>`
- [x] Walkthroughs 2 and 3 run in a scratch clone, so the real checkout, its reviews directory, the slice branch and `main` are untouched: `git clone --branch <slice branch>` into a temporary directory and plant a defect there as a commit. From inside the clone (reviews are saved relative to the working directory), with the slice checkout's `.venv/bin/sq`: `sq review code 954 --max 2 -v`, then `sq run P6 954 --max-cost 10 -p merge=false -v`. Check what the design's walkthrough lists: the first file's shape is unchanged; the round file has `revision_number: 1`, the "Earlier findings" table, `carried-from: 0` on any open finding and the summary counts; the run state holds `review_range_end` for the first review and the round, two different shas; the round file's `Round diff:` line is a range between those two shas, not the slice's merge-base range. The round prompt's content is covered by Task 12's and Task 17's tests (a pipeline review stores no prompt). Delete the clone after
- [x] Full suite, `ruff format`, `ruff check` and `pyright` pass; every design Test Case line maps to a test written in Tasks 3–21 (add any found missing)
- [x] One line per walkthrough result under this task; they are committed with Task 27

- Walkthrough 1 (20261215): `sq review code --commit 85834d57 --json --no-save` (a few lines of `parsers.py`, hunks at new-side lines 22, 155-156, 1082-1098, 1151) gave CONCERNS with 7 gating findings and 2 `outside_change` rows, both `pre-existing` CONCERN at `parsers.py:1123` and `:1131`; the nearest hunks end at 1098 and start at 1151, so both are more than 3 lines away. The gating CONCERN at `parsers.py:1093` is inside a hunk. An earlier run on `94ee4b07` moved nothing (its one out-of-diff finding was a NOTE).
- Walkthroughs 2 and 3 ran in a scratch clone of `main` (not of the slice branch: the slice's own diff is thousands of lines) with a planted defect on a branch named like the slice, registered in cf as `wt954-scratch` and removed afterwards, clone deleted. `sq review code 954 --max 2 -v`: first review FAIL (4 findings), round 1 PASS; the round file has `revision_number: 1`, `**Earlier findings:** carried 0, new 2, closed 2`, an "Earlier findings" table (both rows closed by the judge) and `Round diff: 211f369d..cbfba9e8` (a commit and a working-tree tree sha); the first file kept its shape. Both earlier findings closed, so no `carried-from: 0` line was produced; that line is covered by `test_review_round_finish.py` and `test_later_round_executor.py`.
- `sq run P6 954 --max-cost 10 -p merge=false -v`: completed, implement FAIL then loop PASS after one round. The run state holds two different `review_range_end` values, `521e286f` and `21f4f8a3`, neither the slice's merge-base `1d33f7a4`, and the round file's `Round diff:` is `521e286f..21f4f8a3`. Round file: `revision_number: 1`, carried 0, new 3, closed 2.
- Found by the walkthrough: `judge.findings-addressed` had the default `output: review`, so every judge call was followed by a "ended its turn without writing the review; asking once more" turn (an extra model call and a WARNING per judge call, 3 to 5 per walkthrough run). Fixed by `output: decisions` in `judge-findings-addressed.yaml`, as the comb has, with a test in `tests/review/test_templates.py`; it goes in Task 27's commit, not Task 25's.
- Full suite: `tests/pipeline` 3848 passed, review/recipes/cli/stats/metrology/benchmark 6541 passed, the rest 2372 passed; `ruff format`, `ruff check` and `pyright` clean. Test Cases: checked against the tests written in Tasks 3-21 by name search; none found missing.

### Task 25: The measurement scripts (D9) — Effort 2
- [x] In `user/reference/review-recall-results/20261122-martian/`: `convert.py` gains an option that adds each review's JSON `outside_change` findings to the entry (D9 scores every finding raised); a new script beside `e12.py` counts hits per run and label on the ten original cases from a labels file of `ten-cases-labels.json`'s shape, over each review's JSON `findings` plus `outside_change`, the same basis as the public set. The directory's `README.md` lists both
- [x] Checked by running each on stored outputs: `convert.py` without the option gives the same entry as before; the new script on the `haiku-line-pass-verified` runs and labels gives the hit counts of `e12.py`'s "without disputed" view

- Decision: the counter is `ten_case_hits.py LABEL LABELS_JSON [RUNS] [--list]`; `convert.py --outside` is refused with a comb (a comb decides on `findings` only). Checked: `convert.py` without the option writes a byte-identical entry file to the old script's on the stored outputs (315 comments, 50 PRs); with the option on stored outputs, which have no `outside_change`, the same; on a synthetic output with one finding and one outside finding it sends 2 comments against 1. The counter on `haiku-line-pass-verified` gives 127 findings, hits 5/3/5, 13 summed, 7/14 ever hit, and 10 adjacent, 96 real, 6 style, 2 wrong, as `e12.py`'s "without disputed" row does.

**Commit**: `chore: add an outside-change option and a ten-case hit counter to the D9 scripts`

### Task 26: Run and score both templates (D9) — Effort 3
- [x] Builds: a git worktree at the commit before Task 23's, outside the repository, with its own `.venv` (`uv sync`); `SQ` is that worktree's `.venv/bin/sq` for the old template and the slice checkout's `.venv/bin/sq` for the new. Recipe `haiku-line-pass`
- [x] Labels: one `REVIEW_LABEL` per template. Before a template's first run, confirm `out/` and `logs/` hold no file under its label; if any does, choose another label (never delete stored outputs)
- [x] Public set: two runs of each template on the 50 PRs (`run_review.sh`, runs 1 and 2), converted with the new option and judged with `judge.sh` and the judge model of the earlier entries. Recall per run and the mean
- [x] Ten original cases: three runs of each template (`REVIEW_CASES=ten-cases.json REVIEW_SAVE=1`, so each run also writes the `.md` the counter reads), every finding in `findings` and `outside_change` labelled by the runbook's hit rule against the 14 known bugs (an agent's labels, stated as such; `haiku-line-pass` has no verifier, so there are no disputed rows to label), counted with Task 25's script. Hits per run and the sum
- [x] The numbers, and how many findings D1 moved outside on the new public runs with each of those that matched a golden comment, written under this task

If the sandboxes under `~/.config/squadron/martian-20261122/` are missing, rebuild them with `setup.py` as the directory's README says; if the harness checkout is missing, clone it again from the repository the README links. The measurement is part of this slice.

- Done so far (20261215). Old template: worktree `/tmp/wt954/old-build` at `a1f40df0` (the commit before Task 23's), own `.venv`, `SQ=/tmp/wt954/old-build/.venv/bin/sq`; new: this checkout's `sq`. Labels `lp-old` and `lp-new`; `out/` and `logs/` held no file under either before the first run. Recipe `haiku-line-pass`. All 260 reviews (2 public runs and 3 ten-case runs, per template) finished, none incomplete or failed. The ten-case sandboxes had been removed, so they were rebuilt as detached worktrees at each case's head under `~/.config/squadron/martian-20261122/ten-cases/` (remove them, and the old-build worktree, in Task 27).
- Public set, scored with `convert.py --outside` (titles only, CONCERN and FAIL, entries `sq-lpold<run>-t` and `sq-lpnew<run>-t`), judge `anthropic/claude-sonnet-4.5` through `judge.sh`, `e13.py` to score. Run 1, all 50 PRs judged with no errors: old 59.7% recall, 32.9% precision (83 of 139 hits, 169 false flags, critical+high 47/66); new 61.9%, 32.0% (86 of 139, 183, 47/66). New moved 12 findings outside the change on run 1; 1 matched a golden comment (grafana#79265, High bug: "Rejected devices are admitted on their next request for the cache lifetime", `pre-existing`).
- Ten original cases, 14 known bugs, three runs per template, every finding labelled by ten blinded agent labellers (one per case, old and new findings shuffled together, told only the hit rule; an agent's labels, not a person's; labels files `ten-cases-labels-lp-old.json` and `ten-cases-labels-lp-new.json`, counted by `ten_case_hits.py`; the label `not-a-hit` was added for a finding that is neither a hit nor adjacent, as precision is not scored). Old: 6, 5, 5 hits, 16 summed, 7/14 bugs ever hit, 22 adjacent, 189 findings of which 24 outside. New: 6, 6, 8 hits, 20 summed, 9/14 ever hit, 24 adjacent, 187 findings of which 13 outside.
- Decision: the OpenRouter balance ran out ($0.36 left; the 49 PRs still to judge for `sq-lpnew2-t` would cost about $3), so all four entries were judged again, extract and dedup included, by Claude Sonnet 5.5 on the Claude subscription through `judge_sdk_proxy.py` (a local OpenAI-style endpoint for the harness; results in `results/claude-sonnet-5-5/`). Old and new are judged alike, so they compare with each other; they do not compare with the earlier Sonnet 4.5 entries, and RESULTS says so. Under Sonnet 4.5 the entries judged without errors were old run 1 59.7%, new run 1 61.9%, old run 2 61.9% recall.
- Public set, Sonnet 5.5, all 50 PRs per entry, no errors (`e13.py`): old run 1 65.5% recall / 36.3% precision (91 of 139 hits, 160 false flags, critical+high 48/66), run 2 61.9% / 33.7% (86, 169, 48/66), mean 63.7%, spread 3.6 points; new run 1 63.3% / 33.0% (88, 179, 50/66), run 2 66.2% / 33.9% (92, 179, 49/66), mean 64.7%, spread 2.9; new minus old +1.1 points.
- New template, findings moved outside the change: run 1 12 (2 matched a golden comment: grafana#106778 High bug, grafana#79265 High bug, both `pre-existing`), run 2 12 (none matched). On the ten cases one moved finding was a labelled hit (trading-data-307 run 3, B1); without it the new template has 19 hits against 16.

### Task 27: Apply the rule and record it (D9) — Effort 2
- [x] The rule: the paragraph ships only when the new mean recall is not below the old and the new summed hits are not fewer. If either fails, `git revert` Task 23's commit on the slice branch
- [x] A dated section in `20261122-martian/RESULTS.md` with every D9 item (both means; each run and the run-to-run spread per template; hits per run; the rule's result; the outside-the-change count and matches from Task 26); an answer with the numbers in `user/reference/review-recall-results/ANSWERS.yaml`
- [x] Walkthrough 4: the dated section reads as D9 requires
- [x] Remove the worktree (`git worktree remove`)

- Decision: the rule passed (new mean public recall 64.7% against 63.7%; ten-case hits 20 against 16), so Task 23's commit stays; no revert. Walkthrough 4: the dated section of `20261122-martian/RESULTS.md` ("Added 2026-12-15: the `code` template paragraph") holds both means, each run and the spread per template, ten-case hits per run, the rule's result, and the outside-the-change count with its golden-comment matches; `ANSWERS.yaml` has `code_template_paragraph`. Worktrees removed: `/tmp/wt954/old-build` and the ten ten-case sandboxes. Also in this commit: the `judge.findings-addressed` `output: decisions` fix from Task 24, `e13.py`, `judge_sdk_proxy.py`, the labels files and the `out/` and `logs/` of the 260 reviews.

**Commit**: `docs: record the code template recall measurement and slice 954 walkthrough`
