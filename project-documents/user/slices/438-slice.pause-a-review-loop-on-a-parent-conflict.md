---
docType: slice-design
slice: pause-a-review-loop-on-a-parent-conflict
project: squadron
parent: user/architecture/420-slices.model-benchmark.md
dependencies: [435]
interfaces: [435]
dateCreated: 20261129
dateUpdated: 20261130
status: complete
---

# Slice Design: pause-a-review-loop-on-a-parent-conflict

## Overview

A slice design review sometimes finds that the design contradicts its parent: the architecture document or the slice plan entry it was written from. The revise loop sends that finding to the writer like any other. The writer cannot settle it, because settling it means giving up the decision or changing the parent, and neither is the writer's call. The finding comes back and the loop ends at FAIL.

[#402](https://github.com/ecorkran/squadron/issues/402) labeled 51 FAIL findings from nine stuck loops. Six were parent conflicts (three raised, then raised again), the only findings a revision did not fix. Two are squadron's, both judged at the commits of their first reviews: 434's D9 against architecture 420's cost-bound rule, and 432's flaw counting against 420's ground-truth rule.

This slice makes a design review loop pause when a review reports such a conflict, before a revise round is spent on it. The Project Manager answers on resume; the writer applies the answer, and the reviews in the rest of that loop are told what was decided.

This is a pipeline change housed in the 420 plan for its index; 420's 20261129 amendment names it.

## Value

User-facing. A `P4`, `P45` or `P456` run stops on the one kind of design finding only the Project Manager can settle, and states the question. Today the same run pauses two rounds later as an exhausted loop, and the Project Manager reads the reviews to find out why.

## Technical Scope

Included:

- A finding tag, `conflicts-with: <file>`, in the slice review template, parsed into the finding and written to the review frontmatter.
- A loop key, `on_parent_conflict: checkpoint`, and the check it turns on.
- A pause kind, `parent_conflict`, with a question built from the tagged findings.
- Resume: the ruling goes to the writer and to the reviews of the paused loop.
- The key on the design loops of `P4`, `P45` and `P456`; `docs/PIPELINES.md`; a CHANGELOG bullet.

Excluded:

- Task, architecture and code reviews; the tasks loops; the batch pipelines. Every labeled conflict was in a design (D3).
- Deciding which side is right, or editing the parent.
- Matching findings across rounds.
- Amoeba answering the new kind. `handle_pause` acts only on `agent_question` (`amoeba/src/amoeba/operations/pause_observed.py:66`), so the pause waits for the Project Manager.
- Replays. A `sq replay` of P4 that pauses on a conflict is classed as a failed run by `replay/outcome.py`; tracked in [#409](https://github.com/ecorkran/squadron/issues/409).

## Dependencies

Slice 435 (complete, on main), whose dedupe merge D6 extends. Also on main: the loop step, `sq run --resume --instructions` (#249), the run outcome document.

Interfaces used: `LoopConfig` and `parse_loop_config` (`pipeline/loop_config.py`); the loop step and sub-field loop loader (`pipeline/steps/loop.py`, `pipeline/loader.py`); `_run_loop_rounds` and `_paused_unfinished` (`pipeline/executor.py`); `ReviewFinding`, `StructuredFinding` (`review/models.py`); the tag regexes and `_TAG_FUSION_RE` (`review/parsers.py`); the frontmatter writer (`review/persistence.py`); `assemble_system_prompt` (`review/review_client.py`); `CheckpointKind`, `_checkpoint_kind`, `checkpoint_document` (`pipeline/run_outcome.py`); `CheckpointState` and `StepResult`; `build_review_revise_definition` (`pipeline/review_revise.py`); `_resume_params` (`cli/commands/run.py`); `RESERVED_PARAMS` (`pipeline/control_params.py`); `_latest_review` and `_findings_block` (`pipeline/actions/dispatch.py`); `_display_recovery` (`cli/commands/run.py`).

## Architecture

| Component | Change |
|---|---|
| `data/templates/slice.yaml` | When to add `conflicts-with:` (D1, D2) |
| `review/parsers.py`, `review/models.py`, `review/persistence.py` | Parse the tag, carry `conflicts_with`, write `conflictsWith` |
| `recipes/dedupe.py` | A merged finding's tag by D6's rule |
| `pipeline/loop_config.py`, `pipeline/loader.py` | The key; rejected on a sub-field loop |
| `pipeline/parent_conflict.py` (new) | Picks the pausing findings and builds the question; the only file check |
| `pipeline/executor.py` | Runs the check; returns PAUSED; the skip on resume; pops the resume param when the loop ends |
| `pipeline/state.py`, `pipeline/run_outcome.py` | Three optional fields on `CheckpointState`; kind and question |
| `pipeline/review_revise.py` | Strips `on_parent_conflict` from the copied loop, as it already forces `on_exhaust` |
| `pipeline/actions/dispatch.py` | Findings block names the conflicting file; asks for the ruling to be recorded |
| `pipeline/actions/review.py`, `review/review_client.py` | A review in the paused loop gets the ruling (D7) |
| `cli/commands/run.py` | Prints the question, review file and resume command; routes a parent-conflict resume's instructions to the resume param |
| `data/pipelines/P4.yaml`, `P45.yaml`, `P456.yaml` | The key on the design loop |

## Technical Decisions

### D1 — A finding names the file it conflicts with
Status: decided

A line under the finding heading, `conflicts-with: <path>`, one spelling, matched case-insensitively. The value is a path relative to the project root, with any `:line` or `#anchor` dropped. Empty, `-` and `none` are absent. The tag joins `category:` and `location:` in the line regexes, in `_TAG_FUSION_RE`, and in body stripping, so a fused tag is split and the tag never stays in the finding text.

Rejected: a category value; the pause must not depend on a label chosen from a free list.

### D2 — A contradiction, never an omission
Status: decided

The template tells the reviewer to tag a finding when the document states a decision, requirement or rule that contradicts the named file, not when it leaves out something the parent requires. An omission is the writer's to add. `NO_INVENTED_GATES_CRITERION` is unchanged; the tag asks for nothing in the document.

### D3 — Design reviews only
Status: decided

Only the slice template and the design loops change. A task file that contradicts its design is the task writer's to fix. The tag, key and check are not design-specific, so a tasks loop can take the key later.

### D4 — What pauses, and where it is checked
Status: decided

A finding pauses the loop when its severity is FAIL (compared through the `Severity` enum, so the lowercase form in finding dicts matches), it has `conflicts_with`, and that path resolves to a file under the project root (`is_file()`). Any other tagged finding is logged at WARNING with its value and treated as an ordinary finding. CONCERN does not pause: the shipped loops accept CONCERNS.

The check reads the review the revise reads: the same `_latest_review` lookup `feedback: review` uses, moved to a shared helper. The loop runs it before each revise round and at exhaustion; at exhaustion the loop pauses as `parent_conflict` with `exhausted` set. `on_parent_conflict` is a loop key beside `on_exhaust` with one value, `checkpoint`; without it no check runs. It is rejected at load on a sub-field loop, which has no check. `sq review --max` copies P4's loop into a run whose state is deleted when the command returns, so `build_review_revise_definition` removes the key from its copy; that command never pauses on a conflict.

### D5 — The pause record and resume
Status: decided

The run's existing pause record, `RunState.checkpoint` (`CheckpointState`), gains three optional fields: question, review file, and the round to run on resume. They default to none, so existing state files load. `checkpoint_document` takes the kind, question and review file from them, not from action results. `_checkpoint_kind` checks it immediately before `loop_exhausted`. `StepResult` carries the record so `_display_recovery` prints the question, the review file and `sq run --resume <id> --instructions "<answer>"`.

Resuming a `parent_conflict` pause sets one control param, `PARENT_CONFLICT_RULING`, listed in `RESERVED_PARAMS` and detected in `_paused_on_parent_conflict`. Its value is the `--instructions` text, or empty with none; `_resume_params` writes the text there instead of to `OVERRIDE_INSTRUCTIONS`, so `_apply_override` never sees it and no later step gets it. The executor pops the param when the loop step ends. Its presence skips the check on the resumed round only, so a later review in the same resume can pause again. Interactive checkpoint overrides keep using `OVERRIDE_INSTRUCTIONS`, unchanged. Then:

- `--instructions`: the round runs with the ruling.
- No instructions: the round runs as today; the Project Manager has chosen to let the writer handle it.
- `--decision accept`: the loop completes as accepted.

A run killed during the resumed round is resumed the same way, with the instructions given again.

These resumes are `sq run --resume` only. A plain `sq run` that matches a run paused this way does not offer to resume it, since Enter would decide with the question off screen. It prints the question, review file and resume command, and starts a new run only if asked (default no).

### D6 — A merged FAIL takes the tag only from a FAIL member
Status: decided (amended 20261130 during implementation)

435's `merge_group` copies the representative's fields. It now sets `conflicts_with` explicitly: the value of the first member, in label order, that has one, else none. When the merged finding is a FAIL, only FAIL members count. So a merged finding pauses exactly when one of its members would alone, and a merged CONCERN still shows the tag.

Amendment: the first version took the tag only from FAIL members and said a CONCERN member's tag stayed on that member's finding in the record. The record has no field for it, and the four-design check lost the 434 conflict that way (both replies tagged it and graded it CONCERN). When a run pauses is unchanged.

### D7 — The ruling reaches the paused loop's reviews, and the document records it
Status: decided

While `PARENT_CONFLICT_RULING` is non-empty, the loop's revise dispatch puts the ruling ahead of its prompt, and the loop's reviews pass it to `assemble_system_prompt`, which adds it after the rules block under a heading saying it is the Project Manager's ruling for this revision and what it decides is not a finding. Popping the param at loop end keeps it from the tasks loop and every later step.

The revise prompt also asks the writer to record the ruling in the document as a decision naming the conflicting files and the date. The files are those the paused review's pausing findings name (D4), no other tagged finding's. That is the durable record; squadron stores no rulings. A later invocation's review is not told and may raise the conflict again.

Rejected: a rulings store, and telling reviewers to skip conflicts the document attributes to a ruling (a writer could silence a finding by claiming one).

## Implementation Details

Finding tag:

```markdown
### [FAIL] D9 checks the cost cap between steps
location: project-documents/user/slices/434-slice.recipe-reviews-in-pipelines.md:212
conflicts-with: project-documents/user/architecture/420-arch.model-benchmark.md
```

Loop key:

```yaml
- loop:
    max: "{max-revisions}"
    until: "{pass-threshold}"
    on_exhaust: checkpoint
    on_parent_conflict: checkpoint
```

The question lists the reviewed document, then per pausing finding its title, conflicting file and location, then the review file, then the two usual answers (the document changes to agree, or the departure stands).

## Integration Points

- 435: D6 extends `recipes/dedupe.py`. A recipe review's merged findings keep the field through `dataclasses.replace` with no change.
- Amoeba: a new checkpoint kind with `question` filled; Amoeba parses unknown kinds into `UnknownKind` (`checkpoint_kind.py`), so nothing breaks. After release, report the kind with `report_release`.
- The loop collapse and `resolve` step (#287) are untouched; a paused loop has not completed.

## Success Criteria

### Functional Requirements

- A tagged finding is parsed, carried, written to frontmatter, and kept through a recipe review and 435's dedupe by D6.
- A loop with the key pauses before the revise round whose review has a pausing finding, with no dispatch in that round, and at exhaustion with `exhausted` set. The run outcome and `sq run` show the kind, question and review file.
- The three resumes behave as D5 says; none pauses again on the same review.
- A resumed revise and the loop's later reviews get the ruling; nothing after the loop does.
- A loop without the key behaves as before. `P4`, `P45` and `P456` validate with `--strict` and set the key on the design loop only.

### Technical Requirements

- `ruff format`, `ruff check`, `pyright` clean; pipeline and review suites pass. Tests that pin a finding's full dict gain the new key in the task that adds it.
- `docs/PIPELINES.md` covers the key, the tag, the pause and the resumes, and notes that a user's own `slice.yaml` override lacks the tag text. CHANGELOG bullet.

### Integration Requirements

The 434 and 432 designs at their first-review commits, reviewed with `haiku-xhigh-x2` (P4's first-review recipe): the known conflict carries the tag. The 437 and 951 designs at their first-review commits: each tag read by hand; a wrong tag is fixed in the template and the four reviews rerun. Results recorded here.

#### Results (20261130): passed

Run from the slice branch with `sq review slice <design> --against <architecture> --cwd <worktree> --model haiku-xhigh-x2 -v`, each design in a detached worktree. `--against` is required when the input is a path. The first-review commit is `git log --all --diff-filter=A --format=%h -- "project-documents/user/reviews/<n>-review.slice.*" | tail -1`. Without `--all` it names the collapsed loop commit for 434 (`70609e29`) and 437 (`f2088146`), where the design is already revised. A first pass at those two commits is not counted. No template change was made. The 434 rows come from a rerun after the D6 amendment; the others from the runs before it.

Tags in the saved reviews (files are under `project-documents/user/architecture/`, shortened to their names):

| Design, commit | Finding | `conflictsWith` | Right? |
|---|---|---|---|
| 434 `58773eb3` | CONCERN "Real reviews are called measurements, but the cost cap is per step and can be crossed" | `420-arch.model-benchmark.md` | Yes (the known D9 conflict) |
| 434 `58773eb3` | CONCERN "The real-work table averages harness-caused zeros into its means" | `420-arch.model-benchmark.md` | Yes |
| 434 `58773eb3` | CONCERN "The row key does not identify the resolved configuration" | `420-arch.model-benchmark.md` | Yes |
| 434 `58773eb3` | CONCERN "The plan's MCP result-shape requirement is deferred without a recorded decision" | `420-slices.model-benchmark.md` | Yes: a stated deferral, though close to an omission |
| 434 `58773eb3` | FAIL "Recipe names that match shipped aliases break squadron's default review model in its own checkout" | `420-slices.model-benchmark.md` | Doubtful: the writer can fix it by renaming, and as a FAIL it would pause |
| 434 `58773eb3` | NOTE "D5 merges uncombed NOTE and PASS findings, which the plan's \"kept findings\" does not list" | `420-slices.model-benchmark.md` | Yes |
| 432 `325c5e7b` | FAIL "Flaws may count with no later commit or issue, against the parent's ground-truth rule" | `420-arch.model-benchmark.md` | Yes (the known conflict) |
| 432 `325c5e7b` | NOTE "Integration Points names a dropped slice as a consumer" | `420-slices.model-benchmark.md` | Yes |
| 437 `5c4400c1` | CONCERN "Reviewer entry shapes go beyond the slice plan" | `420-slices.model-benchmark.md` | Yes |
| 437 `5c4400c1` | NOTE "The slice plan says \"stage\" for the filter; D5 says it is not a stage" | `420-slices.model-benchmark.md` | Yes |
| 437 `5c4400c1` | NOTE "Category filter as a field, not a stage: a deliberate departure from the slice plan's wording" | `420-slices.model-benchmark.md` | Yes |
| 951 `00effa16` | CONCERN "Excluding SDK one-shot dispatch narrows the plan's scope, and the stated reason does not hold" | `900-slices.maintenance-and-refactoring.md` | Yes: a stated exclusion, though close to an omission |
| 951 `00effa16` | NOTE "The plan says rotation \"finishes its turn\"; the design stops at the next tool boundary" | `900-slices.maintenance-and-refactoring.md` | Yes |

951 was written with `--output file` (JSON, `conflicts_with`): this checkout's slice plan does not list 951, so no review file could be named.

Both known conflicts carry the tag. Limits seen:

1. **The 434 known conflict is tagged but would not pause.** The reviewer graded it CONCERN (D4). The first run lost its tag as well, because D6 then dropped a CONCERN member's tag; D6 is amended.
2. **Some replies tag files that are not parents.** Across the two 951 runs, CONCERN replies named the 175 slice design (three times) and `src/squadron/core/usage.py` (once). A merged CONCERN now shows such a tag, and a FAIL one would pause the loop. Accepted: a wrong FAIL tag costs one answer (Risk Assessment).

### Verification Walkthrough

Run from the root of a checkout that has this slice. Steps 1 to 4 call no model; verified 20261130.

1. The shipped pipelines validate:

   ```bash
   for p in P4 P45 P456; do uv run sq run $p --validate --strict; done
   ```

   Each prints `Pipeline '<name>' is valid.` and exits 0.

2. The end-to-end fixture, with fake review, dispatch, cf-op and summary actions:

   ```bash
   uv run pytest tests/pipeline/test_parent_conflict_e2e.py -v
   ```

   3 passed. P4 pauses before the revise dispatch; the run's checkpoint document has `kind: parent_conflict` and the question; a resume with a ruling runs the revise round, and the ruling reaches that dispatch and the next review but not the summary. P45 and P456 keep the ruling inside the design loop.

3. The pause, the resumes, the dedupe tag and `sq review --max`:

   ```bash
   uv run pytest tests/pipeline/test_parent_conflict.py tests/pipeline/test_parent_conflict_loop.py \
     tests/pipeline/test_parent_conflict_resume.py tests/pipeline/test_parent_conflict_e2e.py \
     tests/review/test_parent_conflict_ruling.py tests/pipeline/actions/test_dispatch_ruling.py \
     tests/pipeline/test_review_revise.py tests/pipeline/test_review_revise_integration.py \
     tests/recipes/test_dedupe.py -q
   ```

   89 passed.

4. The ruling cannot be set as a param:

   ```bash
   uv run sq run P4 438 --dry-run -p parent_conflict_ruling=x
   ```

   Exit 2: `'parent_conflict_ruling' is reserved; use --instructions (on a parent-conflict pause)`.

5. The live tag check (Integration Requirements). Calls models; the 434 run cost $1.51 and took more than 10 minutes.

   ```bash
   git worktree add --detach ../squadron-438-check-434 58773eb3
   WT="$(cd ../squadron-438-check-434 && pwd)"
   uv run sq review slice "$WT/project-documents/user/slices/434-slice.recipe-reviews-in-pipelines.md" \
     --against "$WT/project-documents/user/architecture/420-arch.model-benchmark.md" \
     --cwd "$WT" --model haiku-xhigh-x2 -v
   grep conflictsWith project-documents/user/reviews/434-review.slice.recipe-reviews-in-pipelines.md
   ```

   Exit 2 (verdict FAIL). A `conflictsWith` naming `420-arch.model-benchmark.md` sits on the cost-cap finding. The other designs run the same way: 432 at `325c5e7b` and 437 at `5c4400c1` against the same file; 951 at `00effa16` against `900-arch.maintenance-and-refactoring.md`, with `--output file --output-path <file>` (grep `conflicts_with`).

   Caveats:
   - The review is saved into the checkout running the command, over the design's existing review, with new files under `reviews/archive/`. Restore the changed files with `git checkout --`, delete the new ones, then `git worktree remove --force ../squadron-438-check-434`.
   - Replies differ between runs: titles, severities and which findings are tagged will not repeat exactly.

Observed pause, from `sq runs list --json` after a one-off P4 run with the fixture's fakes (throwaway `HOME` and repo), `checkpoint` shortened:

```json
{"kind": "parent_conflict", "step": "loop-1", "round": 1, "verdict": "FAIL",
 "review_file": "project-documents/user/reviews/105-review.slice.stub.md",
 "question": "The review of project-documents/user/slices/105-slice.stub.md found a conflict with a parent file. ..."}
```

Known limit: in a loop with `max: 1`, if the resumed round of an exhaustion pause stops for another reason (a usage limit), the next resume reads the pre-loop review. The shipped design loops default to more rounds.

### Test Cases

- Tag fused to a title or prose line: split and parsed. Tag text never remains in the finding body.
- `conflicts-with:` with `:line`, `#anchor`, empty, `-` or `none`: path stripped, or absent.
- Named path is a directory, outside the root, or missing: WARNING with the value, ordinary finding, no pause.
- Tagged CONCERN: no pause.
- Pause before round 1 (pre-loop review) and before round N ≥ 2: the record's round and review file name the review that paused; resume revises from that review.
- Resume skip applies to the resumed round only: a tagged FAIL in that round's review pauses again.
- Dedupe group: tagged FAIL member with an untagged FAIL representative gets the tag; a FAIL group whose only tag is on a CONCERN member gets none; a CONCERN group keeps a member's tag; two tagged FAIL members get the first's value.
- `on_parent_conflict` on a sub-field loop: load error. Any value other than `checkpoint`: validation error.
- `-p PARENT_CONFLICT_RULING=…`: rejected as reserved.
- P45 and P456 resumed with a ruling: the ruling is in the design loop's revise and reviews, and in no prompt of the tasks loop, implement or later steps.
- `sq review slice N --max` with a tagged FAIL: runs to its ordinary exit, no pause.
- State file written before this slice: loads, new checkpoint fields none.

## Risk Assessment

- The reviewer tags too freely and finished runs pause; each wrong tag costs one answer. The reviewer never tags, and nothing changes. D2, the FAIL-only rule, the file check and the four-design check bound both. The key is one line per pipeline.

## Implementation Notes

1. The finding field: template, parser, models, frontmatter, dedupe (D6).
2. The key, its load rules and the check module.
3. The pause: executor, state, run outcome, CLI.
4. The resume: the ruling param, findings block, ruling in the loop's revise and reviews; `review_revise.py` strips the key.
5. The pipelines, the fixture test, docs.
6. The four-design check.

The template edit changes the slice template's hash, so recipe records and recall results before and after this slice are flagged as different configs by 420's comparability rule.
