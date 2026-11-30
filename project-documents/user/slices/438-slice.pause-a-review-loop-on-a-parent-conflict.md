---
docType: slice-design
slice: pause-a-review-loop-on-a-parent-conflict
project: squadron
parent: user/architecture/420-slices.model-benchmark.md
dependencies: [435]
interfaces: [435]
dateCreated: 20261129
dateUpdated: 20261129
status: not_started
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

Resuming a `parent_conflict` pause sets one control param, `PARENT_CONFLICT_RULING`, listed in `RESERVED_PARAMS` and detected in `_paused_unfinished`. Its value is the `--instructions` text, or empty with none; `_resume_params` writes the text there instead of to `OVERRIDE_INSTRUCTIONS`, so `_apply_override` never sees it and no later step gets it. The executor pops the param when the loop step ends. Its presence skips the check on the resumed round only, so a later review in the same resume can pause again. Interactive checkpoint overrides keep using `OVERRIDE_INSTRUCTIONS`, unchanged. Then:

- `--instructions`: the round runs with the ruling.
- No instructions: the round runs as today; the Project Manager has chosen to let the writer handle it.
- `--decision accept`: the loop completes as accepted.

A run killed during the resumed round is resumed the same way, with the instructions given again.

### D6 — A merged finding takes the tag only from a FAIL member
Status: decided

435's `merge_group` copies the representative's fields. It now sets `conflicts_with` explicitly: the value of the first FAIL member, in label order, that has one, else none. A tag on a CONCERN member stays on that member's finding in the record. So a merged finding pauses exactly when one of its members would alone.

### D7 — The ruling reaches the paused loop's reviews, and the document records it
Status: decided

While `PARENT_CONFLICT_RULING` is non-empty, the loop's revise dispatch puts the ruling ahead of its prompt, and the loop's reviews pass it to `assemble_system_prompt`, which adds it after the rules block under a heading saying it is the Project Manager's ruling for this revision and what it decides is not a finding. Popping the param at loop end keeps it from the tasks loop and every later step.

The revise prompt also asks the writer to record the ruling in the document as a decision naming the file and date. That is the durable record; squadron stores no rulings. A later invocation's review is not told and may raise the conflict again.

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

### Verification Walkthrough

1. Integration Requirements above, run with `sq review slice <n> --model haiku-xhigh-x2 -v` on each checkout; `grep conflictsWith` on the review file shows the tag.
2. The end-to-end fixture test runs P4 with a scripted reviewer that tags a FAIL finding: the run pauses before the revise dispatch, `sq runs list --json` shows `"kind": "parent_conflict"` with the question, and `sq run --resume <id> --instructions "<ruling>"` runs one revise round whose prompt and next review carry the ruling.

### Test Cases

- Tag fused to a title or prose line: split and parsed. Tag text never remains in the finding body.
- `conflicts-with:` with `:line`, `#anchor`, empty, `-` or `none`: path stripped, or absent.
- Named path is a directory, outside the root, or missing: WARNING with the value, ordinary finding, no pause.
- Tagged CONCERN: no pause.
- Pause before round 1 (pre-loop review) and before round N ≥ 2: the record's round and review file name the review that paused; resume revises from that review.
- Resume skip applies to the resumed round only: a tagged FAIL in that round's review pauses again.
- Dedupe group: tagged FAIL member with an untagged FAIL representative gets the tag; only a tagged CONCERN gets none; two tagged FAIL members get the first's value.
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
