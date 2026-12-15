---
docType: tasks
slice: review-precision-from-what-happened-to-each-finding
project: squadron
lld: user/slices/955-slice.review-precision-from-what-happened-to-each-finding.md
dependencies:
- 434-recipe-reviews-in-pipelines
- 435-repeated-reviewers-and-finding-dedupe
- 437-line-pass-pair-as-the-code-gate
- 941-review-and-revise-loop-from-sq-review-max
- 953-a-verifier-decides-which-code-findings-gate
projectState: 0.25.13 released; slice 955 design complete (review CONCERNS, Resolution
  committed); no 955 code exists
dateCreated: 20261214
dateUpdated: 20261214
status: complete
turns: 82
promptTokens: 9105542
cachedTokens: 8923865
cacheWriteTokens: 181515
completionTokens: 59969
durationSeconds: 586.4
costUsd: 4.437275
usageRounds: 2
pricedRounds: 2
usageByModel:
  claude-opus-5-5:
    rounds: 2
    costUsd: 4.437275199999999
    completionTokens: 59969
revision_number: 1
---

# Tasks: Review Precision from What Happened to Each Finding

## Context Summary
- When a `feedback: review` dispatch answers a pipeline review, each CONCERN and FAIL finding gets one outcome (`fixed`, `wrong`, `intended`, `not-worth-fixing`) and a one-line reason, parsed from `Finding <n>: <outcome> - <reason>` lines in the reply. Outcomes go to a `review_outcomes` metrology record, one per review. `fixed` is checked against the files changed since the dispatch started. `sq review outcome show|set` records an outcome after the run, and `/sq:monitor` uses it. `sq stats outcomes` counts outcomes per recipe, reviewer and category.
- All decisions are in the slice design (the `lld` above). A task that implements a decision cites it (D1–D7); read that part first. The design governs where this file is brief.
- Order: pure vocabulary, parser and fix check; the record and its store; reviewer attribution; opening the record in the review action; where a revise dispatch starts; the labelled prompt and recording the answers (one commit, so no commit asks for answers and ignores them); the real-reply fixture; the CLI and monitor; the report; docs and the walkthrough.
- Slice 954 (an interface, not started) lands after this slice. Its pre-existing findings are kept from the reviser; when it lands, it excludes them in `answerable` (Task 1), the one place that decides which findings are answered.
- Out of scope (design § Technical Scope): parsing `## Resolution` sections, findings a recipe did not gate, reviews run outside a pipeline, dispatches with no `feedback` key, any change to a verdict, gate, review file or review JSON. Deferred: a record whose review file a later review outside a pipeline replaced (#417).
- Next: Phase 6 on branch `955-slice.review-precision-from-what-happened-to-each-finding`, forked from the target (`cf config get git.integration_branch`, or `main` if empty).

### Rules for every task
- Use `.venv/bin/` tools. Before each commit of code: `ruff format`, `ruff check`, `pyright` (zero errors project-wide), and the tests for the touched area.
- **Existing tests.** Mechanical updates (a moved or renamed name, a changed signature, a pinned set, count or text) are made in the task that makes the change. A test changes what it asserts only where a named design decision reverses the behavior it pins; note each such test under the task. Tests named below are examples, not the whole list.
- Tests make no model call and never touch the real metrology store: inject an `OutcomeStore` (an in-memory fake, added in Task 5) or a `MetrologyStore` on `tmp_path`. `tests/conftest.py` already points `HOME` at a temporary directory.
- Every store, `derive_project_id`, `read_head`, `changed_paths` and `compute_diff_since` call made from async code runs through `asyncio.to_thread` (D1).
- Severity in a review result's finding dicts is lowercase (`"concern"`); compare through `Severity` (`review/models.py`), never a string literal.
- Source paths below are relative to `src/squadron/`, test paths to the repository root.

---

## Part A — Pure rules

## Task 1: Vocabulary, numbering, labels, instruction and parser (D2, D3) — Effort 3
- [x] New package `review/outcomes/` (with `__init__.py`). New `review/outcomes/vocabulary.py`:
  - [x] `AuthorOutcome` (StrEnum): `fixed`, `wrong`, `intended`, `not-worth-fixing`, `unknown`, `unanswered`; each value with the one-line meaning D2 gives, kept in one mapping the prompt reads
  - [x] `ANSWERABLE_OUTCOMES`: the first four, in that order
  - [x] `OutcomeSource` (StrEnum): `reviser`, `after_run`
  - [x] `FixCheck` (StrEnum): `touched`, `untouched`, `not_checked`
- [x] New `review/outcomes/answers.py`, pure, the one place the answer format is defined:
  - [x] `numbered(findings)`: each `dict` entry of a review result's `findings` paired with its 1-based position among the dict entries; non-dict entries are skipped and take no number
  - [x] `answerable(numbered)`: the pairs whose severity, read as `Severity(str(value).upper())` (as `pipeline/parent_conflict.py` does), is CONCERN or FAIL, and whose category is not `TASK_GATE_CATEGORY` (`review/task_gate.py`). The task gate's findings (slice 933) come from a mechanical check, not a reviewer, so they are never labelled, answered or recorded; deciding it here keeps the prompt, the record and both WARNING rules in agreement
  - [x] `finding_label(number)`: `Finding <number>`
  - [x] `outcome_instruction()`: the text of design § API Contracts. It names each of `ANSWERABLE_OUTCOMES` with its meaning and says to answer `fixed` only for a change that was made
  - [x] `parse_answers(reply, numbers)`: per number in `numbers`, the outcome, the reason and, for `unknown`, the line's text, by the rules of D3 (list markers, emphasis and backticks removed; `finding`, optional `#`, a number in `numbers`, then optional whitespace and `:`, `-`, `–` or `—`; case-insensitive whole-word outcome with space, hyphen and underscore read alike; last line with one of the four wins, else the last answer line gives `unknown`, else `unanswered`)
- [x] Nothing under `review/` imports `metrology/`
- [x] Success: all functions pure; the outcome names in the instruction and the parser come from `ANSWERABLE_OUTCOMES`, never literals

## Task 2: Tests for the vocabulary and parser — Effort 2
- [x] New `tests/review/outcomes/test_answers.py`, one test per Test Cases line of the design that the parser or numbering covers:
  - [x] capitals, bold, `not worth fixing` and `not_worth_fixing` read as the outcome
  - [x] `resolved` gives `unknown` with the text kept; `fixedness of the parser` and `wrongly assumed ...` give `unknown`
  - [x] `fixed (parser.py:40)` gives `fixed`; `wrong, the case cannot occur` gives `wrong` with the reason
  - [x] two lines for one finding, `wrong` then `fixed`: `fixed`
  - [x] `Finding 2 — fixed - ...` (em dash), `Finding 2 – wrong ...` (en dash) and `Finding 2 : fixed` read as answer lines
  - [x] prose line `Finding 3 was about the parser`: `unanswered`
  - [x] a line for a NOTE finding's number or a number not in the review: ignored
  - [x] `1. Updated the parser`: not an answer line
  - [x] NOTE, CONCERN, NOTE, FAIL: `answerable(numbered(...))` gives numbers 2 and 4; a non-dict entry between them shifts no number
  - [x] a FAIL finding with the task gate's category (built by `merge_gate_results`, the real gate) is not answerable
  - [x] the instruction names exactly `ANSWERABLE_OUTCOMES`
- [x] Success: tests pass

**Commit**: `feat: add the author-outcome vocabulary and the answer-line parser`

## Task 3: `diff_touches` public and the `fixed` check (D4) — Effort 2
- [x] `review/addressed/verification.py`: rename `_diff_touches` to public `diff_touches`; update its one caller in `verify_outcomes`. Behavior unchanged
- [x] New `review/outcomes/fix_check.py`: `check_fixed(finding_location, part_file, input_files, diff, base_clean)` → `FixCheck`:
  - [x] cited file: `location_path(location)`; when `None` (including `unverified`), the part file, else the review's only input file, else none
  - [x] `not_checked` when the base was not clean, `diff` is `None` (HEAD unreadable), `diff.failed_command` is set, or no file is cited
  - [x] else `touched` when `diff_touches` finds the cited file among `diff.changed_paths`, else `untouched`
  - [x] when the cited file came from a fallback, pass it to `diff_touches` as a bare path (it reads the path through `location_path`)
- [x] Success: pure; `verify_outcomes`'s existing tests pass unchanged

## Task 4: Tests for the `fixed` check — Effort 1
- [x] New `tests/review/outcomes/test_fix_check.py`, one test per Test Cases line: `src/x.py:40` changed → `touched`; cited file deleted by the round (in `changed_paths`) → `touched`; another file changed → `untouched`; nothing changed → `untouched`; `unverified`, single input file changed → `touched`; `unverified`, several input files, no part file → `not_checked`; base not clean → `not_checked`; `diff` `None` or `failed_command` set → `not_checked`
- [x] Success: tests pass

**Commit**: `feat: check a fixed answer against the files the round changed`

---

## Part B — The record

## Task 5: `review_outcomes` record, store and lookups (D1) — Effort 3
- [x] `metrology/models.py`: `RECORD_TYPE_REVIEW_OUTCOMES = "review_outcomes"`; optional envelope field `review_outcomes`; add it to `MetrologyRecord`'s docstring list. `schema_version` does not change
- [x] New `metrology/review_outcome_models.py` (imports the vocabulary from `review/outcomes/vocabulary.py`):
  - [x] `FixBase` (`sha: str | None`, `clean: bool`), `OutcomeFinding` and `ReviewOutcomes` with the fields of design § Database / Storage Schema; `OutcomeFinding.outcome` defaults to `unanswered`, `source` and `fix_check` to `None`
  - [x] `outcome_record_id(project_id, run_id, step_name, iteration, input_files)`: `rout-` plus a sha256 prefix of those fields; the prefix length is a named constant
  - [x] `OutcomeStore` protocol: `save(record)`, `load(record_id) -> ReviewOutcomes | None`, `for_review_file(project_id, path) -> list[ReviewOutcomes]` (oldest `created` first), `for_project(project_id) -> list[ReviewOutcomes]`, `delete(record_id)` (no error when absent)
  - [x] `MetrologyOutcomeStore(open_store)`: opens the store on each call, as `MetrologyStoreRecipeSink` does (`recipes/recipe_record.py`); writes with `write_record` and deletes with `delete_record`; `load` returns `None` for `FileNotFoundError`; lookups use `iter_records` filtered by `record_type` and `project_id`
  - [x] `metrology_outcome_store(cwd)`: the production store, `resolve_store_dir(cwd)`
- [x] New `tests/metrology/outcome_store_fake.py`: an in-memory `OutcomeStore`, optionally raising a given exception on `save` or `load`, for Tasks 11, 13, 16 and 19
- [x] Success: `pyright` clean
- Decided: `MetrologyOutcomeStore` and `metrology_outcome_store` are in `metrology/review_outcome_store.py`, because `metrology/models.py` imports the record models and the store imports `models.py` (one module would be an import cycle). Design table updated.

## Task 6: Tests for the record and store — Effort 2
- [x] New `tests/metrology/test_review_outcome_models.py` with a `MetrologyStore` on `tmp_path`:
  - [x] round trip of a record holding every outcome, source and fix check
  - [x] `outcome_record_id` is stable for the same inputs and differs when any one differs
  - [x] saving twice with one id leaves one record, the second; `delete` removes it, and deleting a missing id is no error
  - [x] `for_review_file`: two records naming one file come back oldest first; a record of another project is not returned
  - [x] `for_project` returns only that project's `review_outcomes` records
- [x] `tests/benchmark/recall/test_recall_store.py`: a `review_outcomes` record in the store is not returned by `list_recipe_reviews`
- [x] Success: tests pass

**Commit**: `feat: add the review_outcomes metrology record and its store`

---

## Part C — Reviewer attribution

## Task 7: Reviewers on recipe findings (D6) — Effort 2
- [x] `review/models.py`: `RecipeReviewInfo.finding_reviewers: tuple[tuple[str, ...], ...] = ()`, one tuple per entry of `ReviewResult.findings`, in that order. `ReviewResult.to_dict()` is unchanged
- [x] `recipes/recipe_merge.py`: `merge_recipe` sets it. A dedupe group's tuple holds the `ReviewerOutcome.reviewer` of every member run; a finding raised once and an uncombed NOTE/PASS hold their own reviewer. Each tuple is sorted with no alias twice (a repeated reviewer's runs give one alias). `_kept` returns `(finding, reviewers)` pairs and `merged_findings` returns both lists, so the findings and their reviewers come from one traversal of the dedupe groups; `merge_recipe` reads both
- [x] `pipeline/actions/review_outputs.py`: `FINDING_REVIEWERS = "reviewers"` beside `FINDING_INPUT_FILE`, and `finding_reviewers(finding) -> tuple[str, ...] | None` that accepts a list or tuple of str (run state stores JSON lists) and raises `TypeError` on any other present type, as the module's other readers do
- [x] `pipeline/actions/review.py` `_part_result`: when `result.recipe` is set, copy each tuple onto the matching finding dict under `FINDING_REVIEWERS`. A single-model review's dicts are unchanged
- [x] Success: `fold_review_parts` keeps the key on a split review's findings (it copies each dict)

## Task 8: Tests for reviewer attribution — Effort 2
- [x] `tests/recipes/test_recipe_merge.py` (use `tests/recipes/support.py`): a finding both reviewers raised in an OK dedupe group carries both aliases sorted; a finding raised once carries one; `haiku-xhigh-x2` raising a finding in run 2 carries `haiku-xhigh`; the tuple count equals the findings count
- [x] `tests/pipeline/actions/test_review_recipe.py`: a recipe review's finding dicts carry `FINDING_REVIEWERS`; `tests/pipeline/actions/test_review_action_single_file.py` passes unchanged
- [x] `finding_reviewers` reads a JSON list and raises on a wrong type
- [x] Success: tests pass; the recipe identity pins in `tests/recipes/test_identity_pins.py` are unchanged

**Commit**: `feat: record which reviewers raised each recipe finding`

---

## Part D — Opening the record

## Task 9: `outcome_store` on the run's services and the action context — Effort 2
- [x] `pipeline/run_services.py`: field `outcome_store: OutcomeStore` on `RunServices`, and `outcome_store_of(services)` beside `sink_of`
- [x] `pipeline/models.py`: `ActionContext.outcome_store: OutcomeStore | None = None` (under `TYPE_CHECKING` if the import would cycle)
- [x] `pipeline/executor.py`: `run_pipeline` gains `outcome_store: OutcomeStore | None = None`, built where `recipe_sink` is (`metrology_outcome_store(effective_cwd)` when `None`); the three `ActionContext(...)` constructions that pass `recipe_sink=sink_of(services)` also pass `outcome_store=outcome_store_of(services)`
- [x] The CLI contexts built outside the executor (`commit_run.py`, `fix_prompt_run.py`, `branch_run.py`) keep `None`: they run no review
- [x] Success: `pyright` clean; existing executor tests pass
- Decided: the executor's entry point is `execute_pipeline`; `outcome_store` is its parameter.

## Task 10: `open_outcomes` in the review action (D1, D3) — Effort 3
- [x] New `pipeline/actions/review_outcomes.py`: `OUTCOME_RECORD_KEY` (metadata key) and `async open_outcomes(context, result, recipe, alias)`, where `recipe` is the `RecipeRef` or `None` and `alias` the single-model review's alias:
  - [x] does nothing when `context.outcome_store` is `None` or `result.success` is false. When `answerable(numbered(result.findings))` is empty, deletes the record under this review's id, if one exists (a rerun after a kill whose review now has no gating finding), and opens none
  - [x] builds one `OutcomeFinding` per answerable finding with the number it already has, its `id`, `input_file`, severity, category, location, summary as title, and reviewers: `finding_reviewers(...)` for a recipe review (a recipe finding without the key raises `TypeError`: a writer bug), else a one-alias tuple of `alias` (`ResolvedModel.alias`, else the model id)
  - [x] record fields: run id, `pipeline_name`, step name, iteration, the result's `metadata["template"]` and verdict, `recipe.recipe.name` and `recipe_hash(recipe.recipe)` for a recipe review, `review_files(result)` each made relative to `context.cwd` (a slice-less review saves an absolute path), `fix_base` `None`, project id from `derive_project_id(context.cwd)`, `created` = `updated` = UTC now
  - [x] the id is `outcome_record_id(...)` over `review_input_files(result)`
  - [x] saves it and sets `result.metadata[OUTCOME_RECORD_KEY]` to the record id
  - [x] catches `MetrologyIdentityError`, `MetrologyStoreError` and `OSError` only: one WARNING naming the step, result unchanged
- [x] `pipeline/actions/review.py` `_review`: both `fold_review_parts(...)` returns go through `open_outcomes`. The task gate's return (slice 933) opens no record, because its findings are not answerable (Task 1), and a record an earlier attempt of the step left is deleted like any other
- [x] Success: a review with only NOTE findings opens no record and, in a project with an identity, logs nothing
- Decided: a diff review has no input file, and `each` runs one code-review step name for every slice, so its record id is over the saved review files instead (design D1 updated); otherwise a batch's next item would replace or delete the previous item's record.

## Task 11: Tests for opening the record — Effort 2
- [x] New `tests/pipeline/actions/test_review_outcomes_open.py`, with the fake store on the context:
  - [x] CONCERN and FAIL findings give one record, each `unanswered`, numbers matching `numbered`; the id is in the result's metadata
  - [x] a review file saved under an absolute path is stored relative to `context.cwd`
  - [x] only NOTE findings: no record, no metadata key
  - [x] the same step, run and iteration reviewed again: one record, replaced; reviewed again with only NOTE findings: the earlier record is deleted
  - [x] a recipe finding without `FINDING_REVIEWERS`: `TypeError`; the task gate's FAIL return opens no record
  - [x] split review with two parts each holding `F001`: two findings with different numbers
  - [x] recipe review: recipe name and hash set, reviewers from `FINDING_REVIEWERS`; single-model review: the step's alias
  - [x] `MetrologyStoreError`, `MetrologyIdentityError` and `OSError` on save: one WARNING, the review result unchanged; a `ValueError` propagates
  - [x] no store on the context: no record, no WARNING
- [x] Success: tests pass

**Commit**: `feat: open a review_outcomes record for each pipeline review with gating findings`

---

## Part E — The reviser answers

## Task 12: `start_answer` before the reviser runs (D4) — Effort 2
- [x] New `async start_answer(context, review)` in `pipeline/actions/review_outcomes.py`, reading the record id from the review's metadata:
  - [x] when the record has no `fix_base`, writes `FixBase(sha=read_head(cwd), clean=...)`. `clean` is true only when `changed_paths(cwd)` (`pipeline/guarded_commit.py`) lists no path outside `REVIEWS_DIR` (`review/persistence.py`): a review step saves its file there without committing it. An error string reads as not clean. A set `fix_base` is kept
  - [x] no store on the context, or no answerable finding: nothing, silently. Answerable findings but no record id: one WARNING. An id whose record `load` returns `None`: one WARNING, nothing written
  - [x] the same three exceptions as `open_outcomes` are caught with one WARNING; anything else propagates
- [x] `dispatch.py` `_dispatch`, when `feedback` is set: `start_answer` with `latest_review(...)` after the kept-artifact check and before routing
- [x] Success: nothing reads `fix_base` yet

## Task 13: Tests for `start_answer` — Effort 2
- [x] New `tests/pipeline/actions/test_review_outcomes_answer.py`, real git in `tmp_path` and the fake store:
  - [x] clean tree: `fix_base` holds HEAD and `clean` true; dirty tree: `clean` false; only an untracked saved review file under `REVIEWS_DIR`: `clean` true; HEAD unreadable: `sha` `None`
  - [x] `fix_base` already set: kept
  - [x] no record id: one WARNING; an id with no record: one WARNING, nothing written
  - [x] `MetrologyStoreError`, `MetrologyIdentityError` and `OSError`: one WARNING each, the dispatch result unchanged
- [x] Success: tests pass

**Commit**: `feat: record where a revise dispatch starts`

## Task 14: The labelled feedback prompt (D3) — Effort 2
- [x] `pipeline/actions/dispatch.py` `_findings_block(review, *, labelled=False)`: with `labelled`, each line starts `- <finding_label(n)> [<severity>] ...` using `numbered`, with the location, part-file and conflict suffixes it has today, and `outcome_instruction()` follows `REVISE_GUIDANCE`. Without it the block is byte-identical to today
- [x] `_resolve_feedback_prompt` passes `labelled=True` only when `answerable(numbered(review.findings))` is not empty. `_resolve_prompt_from_prior_review` is unchanged. The "Revise ... in place" line and any embedded documents still follow the block, so the existing `endswith` pins in `tests/pipeline/actions/test_dispatch_revise_embed.py` hold
- [x] Update the two tests the design names in `tests/pipeline/actions/test_dispatch.py` (D3 reverses what they pin): `test_single_file_prompt_is_unchanged` (now the labelled text and instruction) and `test_multi_file_prompt_lists_every_file_and_tags_findings` (labelled lines). Note both under this task
- [x] New tests in `tests/pipeline/actions/test_dispatch.py`: NOTE, CONCERN, NOTE, FAIL gives labels 1–4 and the instruction; a NOTE-only review's feedback prompt equals the unlabelled one, and so does a task-gate FAIL review's; the instruction comes after `REVISE_GUIDANCE` and before the "Revise ... in place" line
- [x] Success: `test_fallback_path_appends_revise_guidance`, the direct `_findings_block` calls and the embed tests pass unchanged

- Changed (D3 reverses what they pin): `test_single_file_prompt_is_unchanged`, renamed `test_single_file_prompt_is_labelled`, and `test_multi_file_prompt_lists_every_file_and_tags_findings` now expect labelled lines.

## Task 15: `record_answers` after the post-action checks (D3, D4) — Effort 3
- [x] New `async record_answers(context, dispatch_result)` in `pipeline/actions/review_outcomes.py`, finding the record as `start_answer` does (same WARNING rules for no id and an id with no record):
  - [x] `parse_answers` over the record's numbers on `outputs["response"]` (absent or not a str: one WARNING, nothing recorded)
  - [x] `compute_diff_since(fix_base.sha, cwd=...)` once, only when some answer is `fixed` and `fix_base.sha` is set. One WARNING when `fix_base.sha` is `None` or the diff has a `failed_command`; the `fixed` answers are then `not_checked`
  - [x] `check_fixed` per `fixed` answer; writes outcome, reason, `answer_text`, source `reviser` and `fix_check` onto every finding that is not `after_run`; sets `updated`; clears `fix_base`, so a later dispatch answering the same record measures from its own start; saves
  - [x] one WARNING with the count when answerable findings stay `unanswered`
  - [x] no store on the context, or no answerable finding: nothing, silently; the three exceptions are caught with one WARNING
- [x] `pipeline/executor.py`: after the POST_ACTION events and the cost-cap check, when the action is a dispatch whose params have `feedback` and the result still succeeds, `record_answers(ctx, result)`. A post-action check (e.g. `squadron.dispatch-artifact`) can still pause the step after the reply, so the dispatch itself does not record. A failed or paused dispatch records nothing

- Decided: a finding the reply leaves `unanswered` gets no `source`, since nobody gave it an outcome (design D3 updated).

## Task 16: Tests for recording answers — Effort 3
- [x] In `tests/pipeline/actions/test_review_outcomes_answer.py`, one test per Test Cases line the dispatch covers:
  - [x] reply with answers: outcomes, reasons and source `reviser` recorded; `unknown` keeps its text
  - [x] reply with no answer line: all `unanswered`, one WARNING with the count
  - [x] NOTE-only review, and a task-gate FAIL review: no record, prompt unchanged, no WARNING from the dispatch
  - [x] split review with two parts each holding `F001`: `Finding 1` lands on the first part's finding and `Finding 3` on the second's
  - [x] `fixed` with the cited file committed by the dispatch: `touched`; base not clean: `not_checked`; `fix_base.sha` `None` or the diff fails: `not_checked` and a WARNING
  - [x] dispatch commits, pauses with a question, and is resumed: `fix_base` is the first attempt's, the committed file reads `touched`, the resumed reply's answers are recorded; the paused attempt recorded nothing
  - [x] a review answered twice by a reviser: the second answers replace the first, and the second round's `fix_check` is measured from the second dispatch's start; an `after_run` answer stays
  - [x] answerable findings but no record id, or an id with no record: one WARNING, the dispatch completes
  - [x] `MetrologyStoreError`, `MetrologyIdentityError` and `OSError` in `record_answers`: one WARNING each, the dispatch result unchanged
- [x] Executor tests (as `tests/pipeline/test_loop_collapse_executor.py` drives steps, with a stubbed agent):
  - [x] a `feedback: review` dispatch through the executor records the reply's answers
  - [x] a dispatch whose POST_ACTION check fails after its reply records nothing
  - [x] a planning loop's resolve dispatch records outcomes for the loop's final review
- [x] Success: tests pass; the whole `tests/pipeline` suite passes

**Commit**: `feat: label findings in the revise prompt and record the reviser's outcome for each`

## Task 17: Parser fixture from a real revise reply — Effort 2
- [x] In a scratch git repository with a planted bug and a committed `issue.md`, run design § Verification Walkthrough step 1 with this branch's `.venv/bin/sq`, setting `metrology.project_id` to `scratch-955-fixture` so its records stay apart from the walkthrough's (live spend under `--max-cost 5` is authorized). If the fix step's review has no CONCERN or FAIL finding, plant a second defect the issue does not mention and run again
- [x] Take the `revise` dispatch's `outputs.response` from the run's state file (`~/.config/squadron/runs/<run-id>.json`) and save it as `tests/review/outcomes/fixtures/revise_reply.txt`, with the review's answerable numbers noted in the test
- [x] Add a test in `tests/review/outcomes/test_answers.py` that parses the fixture and asserts each finding's outcome as the reply gives it. If the reply has no answer line, the prompt is wrong: fix the instruction in `answers.py`, rerun, and note what changed under this task
- [x] Success: the fixture test passes
- Run `run-20261215-fix-reviewed-bb6fad02`; the fixture is the first revise reply, answering the fix step review (answerable numbers 1 and 2). Both findings read `fixed` / `touched` in the store.

**Commit**: `test: parse a reply captured from a real revise dispatch`

---

## Part F — After the run

## Task 18: `sq review outcome show` and `set` (D5) — Effort 3
- [x] New `cli/commands/review_outcome.py` with `outcome_app`; register it in `cli/app.py` as `review_app.add_typer(outcome_app, name="outcome")` before `review_app` is added to `app`
- [x] Both commands make `<review-file>` relative to the current directory, as `open_outcomes` makes stored paths relative to the run's `cwd`, resolve the project with `derive_project_id(cwd)` and read through `metrology_outcome_store(cwd)` (one module-level factory, so tests can replace it)
- [x] `show <review-file> [--json]`: every record for the file, oldest first; each headed by run id and iteration, then per finding: number, severity, location, title, outcome, source, reason. `--json` prints the records as a list
- [x] `set <review-file> <number> <outcome> --reason TEXT`: `<outcome>` limited to `ANSWERABLE_OUTCOMES`; writes to the newest record, source `after_run`, `fix_check` `not_checked` for `fixed`, `updated` now. Replaces `unanswered`, `unknown` or `after_run`; refuses a `reviser` answer, naming it
- [x] Exit 1 with the reason, writing nothing: no record for the file, a number not in the record, a reviser's answer, no project identity
- [x] Success: `sq review outcome --help` lists both commands

## Task 19: Tests for the outcome commands — Effort 2
- [x] New `tests/cli/test_review_outcome.py` (CliRunner, fake store through the factory): `show` lists two records oldest first and `--json` parses; `set` on `unknown` replaces it with source `after_run` and `fix_check` `not_checked`; `set` on a reviser's answer exits 1 naming it; `set` with an unknown number or a file with no record exits 1 and writes nothing; `set` with an outcome outside the four is refused; two records for one file: `set` writes the newest
- [x] Success: tests pass; existing `sq review` CLI tests pass

## Task 20: `/sq:monitor` records outcomes (D5) — Effort 1
- [x] `commands/sq/monitor.md` and `commands/agents/sq-monitor/SKILL.md`, the same text in both:
  - [x] Step 4: run `sq review outcome show <review-file> --json`, match the newest record's findings to the review's by title and location; NOTE and PASS findings get no outcome
  - [x] Step 5: record an outcome with `sq review outcome set` only for a listed finding whose outcome is `unanswered`, `unknown` or source `after_run`; a reviser's answer is left as it is. Use D5's table (fixed, dropped not valid, dropped intended, dropped not important, filed or commented on an issue with no change: `not-worth-fixing` with the issue number in the reason)
- [x] `tests/cli/test_install_commands.py`: a test parametrized over both files, as the existing monitor tests are, asserting Step 4 holds `sq review outcome show` and Step 5 holds `sq review outcome set` and `reviser`
- [x] Success: tests pass

**Commit**: `feat: add sq review outcome show and set, and record outcomes from /sq:monitor`

---

## Part G — The report

## Task 21: `sq stats outcomes` (D7) — Effort 3
- [x] `recipes/recipe_record.py`: `recipe_label(name, recipe_hash)` returning `<name> [<first 8 of hash>]`, moved from the inline label in `benchmark/recall/real_work.py` `_row_cells`, which now calls it. The design says the real-work table already has such a function; it does not, so this task extracts it. `tests/benchmark/recall/test_real_work.py` passes unchanged
- [x] New `stats/outcome_report.py`, rows and rendering in one module:
  - [x] rows from a list of `ReviewOutcomes` for three groupings, each also keyed by template: recipe (`recipe_label` for a recipe review, else the alias), reviewer (the finding's reviewers joined with ` + `), category
  - [x] columns and counts exactly as D7: Reviews (records with at least one finding in the row), Findings, Fixed (`touched` or `not_checked`), Fixed (cited file untouched), Wrong, Intended, Not worth fixing, Unknown, Unanswered, Wrong of answered (`wrong/answered`, both counts)
  - [x] heading lines as D7: records, reviews and findings read, findings answered after the run; that outcomes are the reviser's, a person's or the monitor's own claim and nothing checked `wrong`, `intended` or `not worth fixing`; what "cited file untouched" also covers; that findings a recipe did not gate are not counted
  - [x] no records: one "no records" line
- [x] `cli/commands/stats.py`: `@stats_app.command("outcomes")` with `--since YYYYMMDD` (records created on or after; a bad date exits 1), reading the project's records through `metrology_outcome_store(cwd)` and `derive_project_id(cwd)`; no project identity exits 1 with the reason
- [x] Success: exit 0 with records or with none

- Decided: a record is one per review, so the heading gives one count for records and reviews.

## Task 22: Tests for the report — Effort 2
- [x] New `tests/stats/test_outcome_report.py`: each row's seven outcome columns sum to its Findings; `fixed` with `untouched` counts only in the untouched column; a finding raised by both recipe reviewers is one `haiku + haiku-xhigh` row in the reviewer table; a design review and a code review never share a row; Wrong of answered shows both counts; the heading lines are present
- [x] `tests/cli/test_stats.py`: `sq stats outcomes` with records prints all three tables; `--since` after every record prints the "no records" line and exits 0
- [x] Success: tests pass

**Commit**: `feat: add sq stats outcomes`

---

## Part H — Docs and verification

## Task 23: Docs and CHANGELOG — Effort 1
- [x] `docs/PIPELINES.md` `feedback` row: the numbered findings, the outcome instruction when the review has a CONCERN or FAIL finding, and that the reply's outcomes are recorded
- [x] `docs/COMMANDS.md`: sections for `review outcome show|set` (under `## review`) and `stats outcomes`
- [x] `CHANGELOG.md` `## [Unreleased]`: `### Added` bullets for the recorded outcomes, `sq review outcome` and `sq stats outcomes`
- [x] Success: every command and option in the docs exists in `--help`

**Commit**: `docs: document review outcomes and sq stats outcomes`

## Task 24: Verification walkthrough — Effort 2
- [x] Run design § Verification Walkthrough steps 1–4 with this branch's `.venv/bin/sq` in a fresh scratch repository with project id `scratch-955`, so the store holds only this walkthrough's records for that project (Task 17's used `scratch-955-fixture`); record each step's result in one line under this task
- [x] Step 5 runs in the squadron checkout, on the slice branch: `sq run P4 954 --max-cost 10` (authorized live spend). Slice 954 is the plan's next slice and has no design; a design pass's spend does not depend on the slice's effort, and the cap bounds it. After checking `show` and `sq stats outcomes`, revert the run's commits with `git revert --no-edit <first>^..<last>` (git reverts newest first), so no 954 design merges with this slice; note the run id and reverted commits here
- [x] A step that fails: diagnose and fix it under the task that owns the code (with its test), note the fix here, and still run the steps that do not depend on it
- [x] Success: steps 1–5 give what the design says

Results (20261214):
- Step 1: scratch `/tmp/sq955-walk.38CDcV`, run `run-20261215-fix-reviewed-1b06f558` completed with PASS after two revise rounds. A first attempt (`…-c20b5227`) failed on a clean-tree check because the output was redirected into the scratch repository.
- Step 2: the fix step's review has one record, one CONCERN finding, `fixed [reviser]` with a reason.
- Step 3: `set 1 wrong` exited 1 and named the reviser's answer.
- Step 4: the loop's review file has one record (`fixed`); the report row `code | haiku-line-pass [a387f114]` shows 2 findings, both Fixed. This run left nothing unanswered, so `set` was run on Task 17's fixture record (`scratch-955-fixture`): the unanswered finding became `wrong [after_run]`.
- Step 5: not run in the checkout. The pipeline running this step holds the project lock, and planning commits require the integration target. Ran in a throwaway clone (`main` at `15d95817`) with its own `CONTEXT_FORGE_DATA_DIR`, under project id `scratch-955-p4`: run `run-20261215-p4-a8cfcbc5`, $9.85. The design review's record has 24 findings, 17 Fixed and 7 Fixed (cited file untouched), 0 unanswered, and the report has `slice` rows. Nothing was committed in the checkout, so nothing was reverted; the run's commits (`e7c369ee`, `3edb75d4`) exist only in the clone.
- The 7 untouched answers are design findings whose location is source code, fixed in the design document. This is D4 as written; noted in the walkthrough as a caveat.

## Task 25: Close out — Effort 1
- [x] Full `ruff format --check`, `ruff check`, `pyright` and `pytest` pass; record the counts under this task
- [x] Check every Success Criteria line of the design against the task that made it true; mark the design `status: complete` and plan entry 48 `[x]`
- [x] DEVLOG entry per `prompt.ai-project.system.md` § Session State Summary

**Commit**: `docs: close out slice 955`

Results (20261214): `ruff format --check` clean (1582 files), `ruff check` clean, `pyright` 0 errors. `pytest` run in three parts: `tests/pipeline tests/review` 5190 passed, 6 skipped; `tests/metrology tests/benchmark tests/cli` 4476 passed, 1 skipped, 4 deselected; the rest 2900 passed, 1 skipped. All design Success Criteria hold.
