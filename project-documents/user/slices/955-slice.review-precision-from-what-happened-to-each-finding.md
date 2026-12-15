---
docType: slice-design
slice: review-precision-from-what-happened-to-each-finding
project: squadron
parent: project-documents/user/architecture/900-slices.maintenance-and-refactoring.md
dependencies: []
interfaces:
- 953-a-verifier-decides-which-code-findings-gate
- 954-later-review-rounds-look-only-at-what-changed
dateCreated: 20261214
dateUpdated: 20261214
status: complete
turns: 32
promptTokens: 2429264
cachedTokens: 2272884
cacheWriteTokens: 156332
completionTokens: 37776
durationSeconds: 397.5
costUsd: 4.467671
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-fable-5-2:
    rounds: 1
    costUsd: 4.4676712
    completionTokens: 37776
---

# Slice Design: review-precision-from-what-happened-to-each-finding

## Overview

Nothing measures how many of a review's findings on real work were right. The recall benchmark scores precision against a key, and the real-work table has counts and cost only. What the author did with each finding is the missing answer.

This slice records that answer and reports it. When a revise step answers a review, each CONCERN and FAIL finding gets one outcome from a closed set (fixed, wrong, intended, not worth fixing) with a one-line reason. The outcomes are stored in the metrology store. A person or `/sq:monitor` can record an outcome after the run for a finding no reviser answered. `sq stats outcomes` counts the outcomes per recipe, reviewer and finding category.

The Project Manager placed this slice in the maintenance plan (entry 48), beside slices 953 and 954, which it exists to judge. The maintenance architecture excludes new feature areas; the placement is the Project Manager's and this design does not move it. The slice changes no verdict, no gate and no pipeline default.

## Value

Developer-facing. A recipe or review-template change can be judged on real runs: the share of its findings that the author called wrong, before and after.

The outcome is the author's own claim. `wrong`, `intended` and `not worth fixing` are an opinion nothing checks, and the report says so in its heading. `fixed` is checked against the round's diff where that is mechanical (D4). Effort: 3/5.

## Technical Scope

Included: the outcome record, the reviser's answer lines and their parser, the check of `fixed`, reviewer attribution on recipe findings, `sq review outcome show` and `set`, and `sq stats outcomes`. Design, task and code reviews are all covered, and so is a planning loop's `resolve` step, because all of them answer through a `feedback: review` dispatch.

Excluded:

- Parsing existing free-text `## Resolution` sections (plan baseline (e)). The resolve step still writes that section as it does today.
- Findings a recipe did not gate (the category filter, 953's verifiers). They are never sent to a reviser, so they have no outcome and are not in the record or the report.
- A review run outside a pipeline (`sq review code` with no `--max`). It has no reviser and opens no record.
- A dispatch with no `feedback` key that follows a review. Its prompt is unchanged and it records nothing.
- A set of known-clean changes for counting harmful false flags, and acting on the numbers.
- Any change to a verdict, a gate, a review file or a review's JSON output.

## Dependencies

### Prerequisites

All complete: 434 (recipe reviews), 435 (repeated reviewers and dedupe groups), 437 (the category filter), 953 (verifiers), 941 (review-and-revise loops), #287 (the loop's resolve step).

### Interfaces Required

- `ActionResult.findings` and `metadata` of a review action, `latest_review` and `review_input_files` (`pipeline/actions/review_outputs.py`).
- `location_path` (`review/parsers.py`) and `_diff_touches` (`review/addressed/verification.py`), which this slice makes public as `diff_touches`.
- `compute_diff_since` and `RoundDiff` (`review/addressed/screens.py`), and `read_head` (`pipeline/head_stamp.py`).
- `MetrologyStore.write_record`, `load_record` and `iter_records`; `RunServices` (`pipeline/run_services.py`).
- `ReviewerOutcome.reviewer` and the dedupe groups in `recipes/recipe_merge.py`; `recipe_hash` (`recipes/recipe_record.py`).

## Architecture

### Component Structure

| Module | Change |
|---|---|
| `review/outcomes/vocabulary.py` (new) | `AuthorOutcome`, `ANSWERABLE_OUTCOMES`, `OutcomeSource`, `FixCheck` (D2). In `review/` because `review/` never imports `metrology/`. |
| `review/outcomes/answers.py` (new) | Pure. The one place the answer format is defined: `numbered(findings)`, `finding_label(number)`, the outcome instruction text and `parse_answers(reply, numbers)` (D3). |
| `review/outcomes/fix_check.py` (new) | Pure: `check_fixed(finding, input_files, diff)`, built on `location_path` and `diff_touches` (D4). |
| `review/addressed/verification.py` | `_diff_touches` becomes public `diff_touches`. |
| `metrology/review_outcome_models.py` (new) | `OutcomeFinding`, `FixBase`, `ReviewOutcomes`, the record id and the `OutcomeStore` protocol. |
| `metrology/review_outcome_store.py` (new) | The protocol's `MetrologyStore` implementation and the two lookups (by review file, by project). Apart from the models because `metrology/models.py` imports them. |
| `metrology/models.py` | `RECORD_TYPE_REVIEW_OUTCOMES`; the optional envelope field `review_outcomes`. |
| `pipeline/actions/review_outcomes.py` (new) | `open_outcomes`, `start_answer` and `record_answers` (below), and the metadata key `OUTCOME_RECORD_KEY`. |
| `pipeline/actions/review.py` | Calls `open_outcomes` on the result it returns; puts `FINDING_REVIEWERS` on a recipe review's finding dicts. |
| `pipeline/actions/review_outputs.py` | `FINDING_REVIEWERS`, beside `FINDING_INPUT_FILE`. |
| `pipeline/actions/dispatch.py` | `_resolve_feedback_prompt` asks `answers.py` for the labels and the instruction; a `feedback` dispatch calls `start_answer` before the agent and `record_answers` after it succeeds. `_resolve_prompt_from_prior_review` is unchanged. |
| `recipes/recipe_merge.py`, `review/models.py` | `RecipeReviewInfo.finding_reviewers` (D6). |
| `pipeline/run_services.py`, `pipeline/models.py`, `pipeline/executor.py` | `outcome_store` on `RunServices` and `ActionContext`, built where `recipe_sink` is. A context with none opens no record. |
| `cli/commands/review_outcome.py` (new) | `sq review outcome show` and `set` (D5). |
| `stats/outcome_report.py` (new), `cli/commands/stats.py` | `sq stats outcomes`: rows and rendering in one module (D7). |
| `commands/sq/monitor.md`, `commands/agents/sq-monitor/SKILL.md` | Steps 4 and 5 record outcomes (D5). |

### Data Flow

1. A pipeline's review action finishes. If the result has a CONCERN or FAIL finding, `open_outcomes` writes a record listing each one as `unanswered` and puts the record's id in the result's `metadata`.
2. A `feedback: review` dispatch takes the latest review in scope, as today. `start_answer` writes the record's `fix_base` if it has none (D4). The prompt labels every finding with its number and ends with the outcome instruction.
3. After the agent's reply, `record_answers` parses the answer lines, checks each `fixed` against the diff since `fix_base`, and updates the record.
4. After the run, `sq review outcome set` writes an outcome for a finding that is still unanswered or unknown.
5. `sq stats outcomes` reads the project's records.

A review that is never answered keeps its findings `unanswered`, which the report counts.

### State Management

One `review_outcomes` record per review, in the metrology store, updated in place. The record id travels in the review result's `metadata`, which run state keeps across a pause. No run state field, review file section or repository file is added.

## Technical Decisions

### D1 — Outcomes are stored as a metrology record, one per review
Status: decided

The record type is `review_outcomes`, in the store that holds `recipe_review` records.

- **Not the review file.** Each round's review is saved to the same path; the replaced round moves to `reviews/archive/`. A section there would have to be parsed back out of current and archived files, which the existing free-text Resolution sections never were.
- **Not run state.** Run state is per run and is read by `sq run`, not by reports.
- **Not a file like 305's gate evidence.** That is one more committed file per round, in markdown, for data only a report reads.

The record stands alone. It copies each finding's number, id, severity, category, location, title and reviewers, because a single-model review (every design and task review today) has no `recipe_review` record. For a recipe review it also holds the recipe name and `recipe_hash(recipe)`, both from the review step's `RecipeRef`. It holds no `recipe_review` record id: the run id, step name and iteration are on both records.

A record is opened only for a review that a pipeline's review action ran and that has at least one CONCERN or FAIL finding. Its id is `rout-` plus a hash of the project id, run id, step name, iteration and the review's input files (a diff review has none, and then its saved review files, since a batch runs one code-review step for every slice), so a review step that runs again after a kill replaces its record and leaves no orphan. A review with no input file and no saved file has nothing to tell a batch's items apart, so it is neither recorded nor deleted, and one with CONCERN or FAIL findings logs a WARNING. When the review that runs again has no such finding, the record under its id is deleted. The task gate's findings (slice 933) are not counted as CONCERN or FAIL findings here: a mechanical check raised them, not a reviewer, so they are never labelled, answered or recorded.

`open_outcomes`, `start_answer` and `record_answers` catch `MetrologyIdentityError` (no stable project identity), `MetrologyStoreError` and `OSError` (the store cannot be read or written). Each logs one WARNING naming the step and returns; the step's result is unchanged, because a lost measurement must not fail a review or a revision. Any other exception propagates. The store, `read_head` and `compute_diff_since` calls run through `asyncio.to_thread`.

An older build ignores the record: every reader filters by `record_type`, and the envelope's schema version does not change.

### D2 — The outcome set is one enum
Status: decided

`AuthorOutcome` holds six values. Four are answers: `fixed`, `wrong`, `intended`, `not-worth-fixing`; `ANSWERABLE_OUTCOMES` names those four and is what the prompt, the parser and the `set` command read. Two are recorded states: `unknown` (an answer line whose outcome is not one of the four; its text is stored) and `unanswered` (no answer line).

Meanings, as the prompt gives them:

- `fixed`: the author changed the artifact to resolve the finding. In a document this covers the revise guidance's Decide, Test and Cut.
- `wrong`: what the finding claims is not true of the artifact.
- `intended`: what it describes is true and is what the design or requirement calls for.
- `not-worth-fixing`: it is true and not intended, and the author left it.

No synonym is mapped. "resolved" or "addressed" is `unknown`.

### D3 — The reviser answers in its reply, one line per finding
Status: decided

`numbered(findings)` gives each dict entry of the review result's `findings` its 1-based position among the dict entries, before any severity filter. `_findings_block` lists the same entries in the same order, and `open_outcomes` takes the CONCERN and FAIL entries with the numbers they already have. The review's own ids cannot serve: a split review folds several parts into one list and each part starts at `F001`.

When the review has a CONCERN or FAIL finding, the `feedback: review` prompt changes in two ways:

- Each finding line starts with its label: `- Finding 3 [concern] <summary> (<location>)`, followed by the part-file and conflict suffixes it has today.
- After the revise guidance it asks for one line per CONCERN and FAIL finding at the end of the reply, in the form `Finding <number>: <outcome> - <reason in one line>`, lists the four outcomes with the meanings of D2, and says to answer `fixed` only for a change that was made.

When the review has no CONCERN or FAIL finding, the prompt is the one sent today, nothing is parsed and nothing is logged.

`parse_answers` reads the whole reply:

- A line is an answer line when, after list markers, emphasis and backticks are removed, it starts with `finding`, an optional `#`, a number that is one of the review's CONCERN or FAIL findings, an optional bracketed or parenthesized tag, and then `:` or a dash. Case does not matter.
- Its outcome is one of the four names when the text after the separator starts with that name as a whole word: the next character is not a letter, or the line ends. Case does not matter, and space, hyphen and underscore read alike. What follows is the reason. Any other text makes the line's outcome `unknown`.
- For each finding, the last answer line with one of the four outcomes wins. With none, the last answer line makes it `unknown` and its text is kept. With no answer line it stays `unanswered`.

`record_answers` writes an outcome only onto a finding that is `unanswered`, `unknown` or already answered by a reviser. An `after_run` answer is never replaced by a reviser's (D5). A dispatch that fails or pauses records no outcome; the dispatch that runs on resume does. `source` is `reviser` on every finding an answer line gave an outcome or `unknown`; a finding left `unanswered` has none.

Rejected: a file the reviser writes (a one-shot agent has no file tools, and the file would land in the round's commit); a second model call that classifies the reply (a guess, at a cost); structured output (the providers differ).

### D4 — A `fixed` answer is checked against the files the round changed
Status: decided

Before the agent runs, `start_answer` reads HEAD and whether the working tree is clean, and writes them to the record as `fix_base` when the record has none. A dispatch resumed after a pause finds `fix_base` set and keeps it, so commits the first attempt made are still measured. The executor's own HEAD stamp cannot serve: it is written after the action returns.

After the reply, the diff is `compute_diff_since(fix_base.sha)`. Each `fixed` answer gets a `FixCheck`:

- `touched`: `diff_touches` finds the cited file among the changed paths.
- `untouched`: it does not.
- `not_checked`: the tree was not clean at `fix_base` (work that was already uncommitted cannot be told from the round's), HEAD could not be read, the diff failed (`RoundDiff.failed_command`), no file is cited, or the answer was recorded after the run.

The cited file is `location_path(location)`. When that is `None`, which includes the `unverified` location a review gives a finding with none, it is the finding's part file (`input_file`) in a split review, else the review's only input file, else nothing.

The report's column for `untouched` is "Fixed (cited file untouched)", the plan's name for it. It is a weak signal by design: a fix made in another file reads `untouched`, and the report's heading says that.

### D5 — An outcome can be recorded after the run
Status: decided

The loop that ends at CONCERNS and pauses for a person is the case this slice exists for, and no reviser answers its last review. Two commands cover it:

- `sq review outcome show <review-file> [--json]`: every record for that review file, oldest first. A loop's rounds share one file, so there can be several. Each is headed by its run id and iteration and lists its findings with number, severity, location, title, outcome and reason.
- `sq review outcome set <review-file> <number> <outcome> --reason TEXT`: records the outcome, with source `after_run`, on the newest record for that file. That record is the review the file on disk holds.

`set` takes only the four answers. It replaces `unanswered`, `unknown` or an earlier `after_run` answer. It refuses to replace a reviser's answer and names it. A review file with no record (a review from before this slice, one run outside a pipeline, or one with no CONCERN or FAIL finding) exits 1 with that reason; nothing is created.

`/sq:monitor` evaluates every finding of a review. Its Steps 4 and 5 gain this: run `sq review outcome show <review-file> --json`, match the newest record's findings to the review's by title and location, and record one outcome for each finding listed there. NOTE and PASS findings are not in the record and get no outcome. The mapping:

| Monitor's decision | Outcome |
|---|---|
| Fixed it in Step 5 | `fixed` |
| Dropped: not valid | `wrong` |
| Dropped: valid, but what the design or requirement calls for | `intended` |
| Dropped: valid but not important | `not-worth-fixing` |
| Filed or commented on an issue, no change made | `not-worth-fixing`, with the issue number in the reason |

### D6 — A recipe finding carries the reviewers that raised it
Status: decided

`merge_recipe` knows each kept finding's reviewer run, and both runs of a dedupe group. It sets `RecipeReviewInfo.finding_reviewers`, one tuple of aliases per finding in `findings` order. The alias is `ReviewerOutcome.reviewer`, so a repeated reviewer's runs give one alias; a tuple is sorted and holds no alias twice. The review action copies each tuple onto its finding dict under `FINDING_REVIEWERS`, as the fold adds `input_file`. A single-model review's finding dicts are unchanged; `open_outcomes` gives its findings the alias the review step named. `ReviewResult.to_dict()` is unchanged.

A finding two reviewers raised is reported under both names joined (`haiku + haiku-xhigh`), as its own row. Counting it under each would make the rows sum to more than the findings.

### D7 — `sq stats outcomes` reports three tables
Status: decided

The command prints one table per grouping: recipe, reviewer, category. Every row is also keyed by review template (code, slice, tasks), since a design review's findings and a code review's are not comparable. One option: `--since YYYYMMDD` (records created on or after).

- **Recipe table key:** the recipe name and the first eight characters of its hash, built by the function the real-work table uses for its label; a single-model review's key is its alias.
- **Columns:** Template, the key, Reviews, Findings, Fixed, Fixed (cited file untouched), Wrong, Intended, Not worth fixing, Unknown, Unanswered, Wrong of answered.
- "Fixed" counts the `fixed` answers whose check is `touched` or `not_checked`; "Fixed (cited file untouched)" counts those whose check is `untouched`. The seven outcome columns are disjoint and sum to Findings. Reviews counts the row's reviews that have at least one CONCERN or FAIL finding. "Wrong of answered" is Wrong over the findings with one of the four answers, shown with both counts.
- **Heading lines:** the counts of records, reviews and findings read, and how many findings were answered after the run; that an outcome is the reviser's, a person's or the monitor's own answer and that nothing checked `wrong`, `intended` or `not worth fixing`; that "cited file untouched" also covers a fix made in another file; that findings a recipe did not gate are not counted.

Not the recall report: these records cover single-model and document reviews, which have no recipe, and nothing here is recall.

## Implementation Details

### API Contracts

```
sq review outcome show <review-file> [--json]
sq review outcome set  <review-file> <number> <fixed|wrong|intended|not-worth-fixing> --reason TEXT
sq stats outcomes [--since YYYYMMDD]
```

Outcome instruction in the revise prompt (shape; the outcome names come from the enum):

```
End your reply with one line for each CONCERN and FAIL finding above:
Finding <number>: <outcome> - <reason in one line>
<outcome> is one of: fixed, wrong, intended, not-worth-fixing (each with its meaning).
```

### Database / Storage Schema

`ReviewOutcomes` (record type `review_outcomes`):

| Field | Meaning |
|---|---|
| `record_id`, `project_id`, `created`, `updated` | Identity and times. |
| `run_id`, `pipeline`, `step_name`, `iteration` | The review step that produced it. |
| `template`, `verdict` | The review's template and verdict. |
| `recipe`, `recipe_hash` | Set for a recipe review, else `None`. |
| `review_files` | The saved review file or files, repository-relative; empty when not saved. |
| `fix_base` | `sha` (`None` when HEAD could not be read) and `clean`; `None` until a reviser starts answering. |
| `findings` | One `OutcomeFinding` per CONCERN and FAIL finding. |

`OutcomeFinding`: `number`, `finding_id`, `input_file`, `severity`, `category`, `location`, `title`, `reviewers`, `outcome` (default `unanswered`), `reason`, `answer_text` (the line, when `unknown`), `source`, `fix_check`.

## Integration Points

### Provides to Other Slices

- **953 and 954** are judged by comparing rows of `sq stats outcomes`: a recipe's row against its verified variant's, and records before and after a change through `--since`.

### Consumes from Other Slices

- The review action's results and the `feedback: review` dispatch (195, 941), the loop's resolve step (#287), the recipe merge (434, 435), the round diff and `diff_touches` (305).

## Success Criteria

### Functional Requirements

- [x] A pipeline review with a CONCERN or FAIL finding writes one `review_outcomes` record listing each such finding as `unanswered`; a review with none writes no record.
- [x] A `feedback: review` prompt for such a review labels every finding with its number and ends with the outcome instruction, whose outcome names come from `ANSWERABLE_OUTCOMES`; for a review with no CONCERN or FAIL finding the prompt is unchanged.
- [x] After a revise dispatch succeeds, each CONCERN and FAIL finding in the record holds the outcome its answer line gave, the reason, and source `reviser`.
- [x] An answer line whose outcome is not one of the four is recorded `unknown` with its text; a finding with no answer line stays `unanswered`. Neither is guessed.
- [x] Each `fixed` answer has a `FixCheck` computed from the diff since the record's `fix_base`.
- [x] A planning loop's resolve dispatch records outcomes for its final review the same way.
- [x] A recipe review's findings carry the reviewer aliases that raised them; a finding from a dedupe group carries both.
- [x] `sq review outcome set` records an `after_run` outcome and refuses to replace a reviser's answer; a reviser's answer does not replace an `after_run` one; `show` lists every record for the file.
- [x] `sq stats outcomes` prints the recipe, reviewer and category tables; every row states its reviews and findings, and its outcome columns sum to its findings.
- [x] The report's heading states that outcomes are the author's claim and what "cited file untouched" covers.
- [x] A `MetrologyIdentityError`, `MetrologyStoreError` or `OSError` while recording logs a WARNING and changes no step's result.
- [x] No existing `## Resolution` section is read by any code this slice adds.

### Technical Requirements

- [x] `parse_answers` and `check_fixed` are tested as pure functions; the parser's fixture includes a reply captured from a real revise dispatch on this prompt.
- [x] The review action, dispatch and CLI paths are tested with an injected `OutcomeStore`.
- [x] Existing tests that pin the feedback prompt are updated: in `tests/pipeline/actions/test_dispatch.py`, `test_single_file_prompt_is_unchanged` and `test_multi_file_prompt_lists_every_file_and_tags_findings`. `test_fallback_path_appends_revise_guidance`, the direct `_findings_block` calls and `tests/pipeline/actions/test_review_action_single_file.py` pass unchanged.
- [x] `docs/PIPELINES.md` (`feedback`), `docs/COMMANDS.md` (`review outcome`, `stats outcomes`) and the CHANGELOG are updated.

### Integration Requirements

- [x] A `fix-reviewed` or P6 run whose first review has a CONCERN finding ends with a record whose findings have reviser outcomes, and `sq stats outcomes` counts them.

### Verification Walkthrough

Run on 20261214. `<checkout>/.venv/bin/sq` is the slice branch's build. Records are per project, so steps 1 to 4 run in a scratch repository with its own project id. Steps 1 and 5 make live model calls.

1. Make a scratch git repository holding `stats.py` (a `moving_average` whose loop is `range(len(values) - window)`, and a `percentile` that indexes `values[int(len(values) * fraction)]`), an `issue.md` naming both bugs and a `.gitignore` with `__pycache__/`. Set the project id, commit everything, then run a reviewed fix:
   ```bash
   cd <scratch> && set -a && . <checkout>/.env && set +a
   <checkout>/.venv/bin/sq config set --project metrology.project_id scratch-955
   git add -A && git commit -m init
   <checkout>/.venv/bin/sq run fix-reviewed 1 --param issue-file=issue.md --param commit-to=current --max-cost 5 -v
   ```
   The run ends `completed`. Do not redirect its output into the scratch repository: the run refuses a tree with uncommitted files. Inside Claude Code, `unset CLAUDECODE` first. If the fix step's review has no CONCERN or FAIL finding there is nothing to record: plant a second defect the issue does not mention and run again.
2. Show the fix step's review, which the loop's first revise answered:
   ```bash
   <checkout>/.venv/bin/sq review outcome show project-documents/user/reviews/0-review.code.fix-0.md
   ```
   One record, for example:
   ```
   run-20261215-fix-reviewed-1b06f558  fix-0  iteration 0
     1. CONCERN `percentile` does not validate `fraction` and returns wrong values for negative input (stats.py:16)
        fixed [reviser] - percentile raises ValueError for fraction outside [0.0, 1.0], with a test added.
   ```
3. Try to replace that answer:
   ```bash
   <checkout>/.venv/bin/sq review outcome set project-documents/user/reviews/0-review.code.fix-0.md 1 wrong --reason "x"
   ```
   Exits 1: `Error: finding 1 has the reviser's answer (fixed: …); it is not replaced`.
4. Show the loop's own review file, then report:
   ```bash
   <checkout>/.venv/bin/sq review outcome show project-documents/user/reviews/1-review.code.review-2.md
   <checkout>/.venv/bin/sq stats outcomes
   ```
   `show` prints one record per round that had a CONCERN or FAIL finding, oldest first, including rounds whose review file a later round overwrote. The report's `code` / `haiku-line-pass [<hash>]` row counts the findings of every record shown in steps 2 and 4, and its outcome columns sum to that number.

   When the last round has CONCERN or FAIL findings they are `unanswered`; record one and confirm `show` gives it that outcome, marked `[after_run]`:
   ```bash
   <checkout>/.venv/bin/sq review outcome set <review-file> 1 wrong --reason "the case cannot occur"
   ```
   It prints `finding 1: wrong`. A loop that ends at PASS has nothing unanswered.
5. Run `P4` on a small slice. It commits design documents on the integration target and takes the project's run lock, so run it in a throwaway clone with its own `cf` store; the slice branch and the real `cf` data are not touched:
   ```bash
   W=$(mktemp -d) && git clone <checkout> $W/squadron && cd $W/squadron
   git checkout -B main origin/955-slice.review-precision-from-what-happened-to-each-finding
   export CONTEXT_FORGE_DATA_DIR=$W/cf-data
   cf init --lite --name sq955-walk && cf set arch 900-arch.maintenance-and-refactoring
   <checkout>/.venv/bin/sq config set --project metrology.project_id scratch-955-p4
   set -a && . <checkout>/.env && set +a
   <checkout>/.venv/bin/sq run P4 954 --max-cost 10 -v
   ```
   After a slice is merged, clone `main` as it is. The run takes longer than ten minutes. On 20261214 it paused with `parent_conflict` before the first revise, and was resumed with `sq run --resume <run-id> --instructions "The document changes to agree with the parent slice plan entry."`. Then:
   ```bash
   <checkout>/.venv/bin/sq review outcome show project-documents/user/reviews/954-review.slice.later-review-rounds-look-only-at-what-changed.md
   <checkout>/.venv/bin/sq stats outcomes
   ```
   The design review's record (`design-0`) has an outcome and a reason on every finding, and the report has `slice` rows. The observed row was `slice | haiku-xhigh-x2 [d18de4e2]`: 24 findings, 17 Fixed, 7 Fixed (cited file untouched), 0 unanswered. The next review's record was all `unanswered` because the loop paused again before answering it.

Caveats found:
- For a document review, a finding whose location is source code and whose fix is an edit to the document reads "Fixed (cited file untouched)" (D4: the cited file is the location's path). All 7 untouched answers in step 5 were of this kind, so that column is not evidence of false `fixed` answers in `slice` and `tasks` rows.
- With `CONTEXT_FORGE_DATA_DIR` set, `cf` copies a legacy `projects.json` into the new directory and says it migrated it. The original files are left in place.

### Test Cases

- Answer line with the outcome in capitals, bold, or written `not worth fixing` / `not_worth_fixing`: read as that outcome.
- `Finding 2: resolved - ...`: `unknown`, text kept.
- `Finding 2: fixedness of the parser` and `Finding 2: wrongly assumed ...`: `unknown`.
- `Finding 2: fixed (parser.py:40)`: `fixed`. `Finding 2: wrong, the case cannot occur`: `wrong`.
- Two answer lines for one finding, the first `wrong`, the last `fixed`: `fixed`.
- A prose line "Finding 3 was about the parser" with no other line for it: `unanswered`.
- Answer line for a NOTE finding or for a number not in the review: ignored.
- `Finding 2 [concern]: fixed` and `Finding 2 (concern): fixed`: `fixed`.
- Two diff reviews with no saved file in one batch: no record, one WARNING each.
- `git status` fails when the dispatch starts: `not_checked`, WARNING with the git message.
- Review with CONCERN findings, reply with no answer line: all `unanswered`, one WARNING with the count.
- Review with only NOTE findings: no record, prompt unchanged, no WARNING from the dispatch.
- Numbered list in the reply (`1. Updated the parser`): not an answer line.
- Review whose findings are NOTE, CONCERN, NOTE, FAIL: the record's findings are numbered 2 and 4, as the prompt labels them.
- `fixed`, location `src/x.py:40`, `src/x.py` changed: `touched`.
- `fixed`, cited file deleted by the round: `touched`.
- `fixed`, cited file not changed, another file changed: `untouched`.
- `fixed`, round changed nothing: `untouched`.
- `fixed`, location `unverified`, single-file document review whose file changed: `touched`.
- `fixed`, location `unverified`, several input files, no part file: `not_checked`.
- `fixed`, working tree not clean when the dispatch started: `not_checked`.
- `fixed`, HEAD unreadable at the start, or the git diff fails: `not_checked`, WARNING logged.
- Dispatch commits, pauses with a question, and is resumed: `fix_base` is the first attempt's; the committed file reads `touched`; the resumed reply's answers are recorded.
- Review step run again in the same run and iteration: one record, replaced.
- Split review with two parts each holding `F001`: two findings with different numbers, each answered separately.
- Review has CONCERN findings but no record id (the open failed): the dispatch logs one WARNING and completes.
- `MetrologyStoreError` on update: WARNING, the dispatch result is unchanged.
- Same review answered twice by a reviser: the second answers replace the first.
- Finding with an `after_run` answer, then a reviser answers the review: the `after_run` answer stays.
- `set` on an `unknown` finding: replaced, source `after_run`, `fix_check` `not_checked` for `fixed`.
- `set` with a number not in the record, or a review file with no record: exit 1, nothing written.
- `set` with an outcome outside the four: refused by the command.
- Two records name the same review file: `show` lists both, `set` writes the newest.
- Finding raised by both reviewers of a recipe: one row key `haiku + haiku-xhigh` in the reviewer table.
- Repeated reviewer (`haiku-xhigh-x2`) raising a finding in run 2: reviewer `haiku-xhigh`.
- `--since` after every record: the "no records" line, exit 0.
- Record written by this build, read by `sq benchmark recall report --real-work`: ignored, table unchanged.

## Implementation Notes

### Development Approach

1. Vocabulary, record model, record type and `OutcomeStore`, with store round-trip tests.
2. `numbered`, the instruction text and `parse_answers`; `diff_touches` made public and `check_fixed`; all pure, with tests on written replies.
3. `finding_reviewers` in the merge and `FINDING_REVIEWERS` on recipe finding dicts.
4. `outcome_store` on `RunServices` and `ActionContext`; `open_outcomes` in the review action.
5. The labelled prompt, `start_answer` and `record_answers` in the dispatch. Capture one real reply here and add the parser test that uses it; the fixture criterion is met at this step, not at step 2.
6. `sq review outcome show` and `set`; the monitor instructions.
7. `sq stats outcomes`.
8. Docs and CHANGELOG; the walkthrough.

### Special Considerations

- `dispatch.py` and `review.py` are far past the file-size guide. This slice adds calls there, not logic; the format, parser and recording are in the new modules.
- The prompt now names three answers that are not a fix. A reviser could use them to avoid work; the next review still gates, and the report shows each row's `wrong` count beside its reviews and findings so a jump is visible.
- The store is per machine, as `recipe_review` records are. Outcomes from runs on another machine are not in this one's report.
