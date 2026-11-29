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

A slice design review sometimes finds that the design contradicts its parent: the architecture document or the slice plan entry it was written from. The revise loop sends that finding to the writer like any other. The writer cannot settle it, because settling it means either giving up the decision or changing the parent, and neither is the writer's call. The finding comes back in the next round and the loop ends at FAIL.

[#402](https://github.com/ecorkran/squadron/issues/402) labeled 51 FAIL findings from nine loops that paused at FAIL. Six were parent conflicts: three raised, and the same three raised again in a later round. They were the only findings in the data that a revision did not fix. The two in this repository:

- 434 design, D9: no cost bound is printed and the cap is checked between steps; architecture 420 requires every measured run to print its bound first.
- 432 design: flaws with no later correcting commit are counted; the architecture's ground-truth rule excludes them.

This slice makes a design review loop pause when the review reports such a conflict, with the question stated, before a revise round is spent on it. The Project Manager answers on resume, the writer applies the answer, and the reviews that follow are told what was decided.

## Value

User-facing. A `P4`, `P45` or `P456` run stops on the one kind of design finding only the Project Manager can settle, and says what the question is. Today the same run pauses two revise rounds later as an exhausted loop with no question, and the Project Manager has to read the reviews to find out why.

## Technical Scope

Included:

- A finding tag, `conflicts-with: <file>`, in the slice review template (`src/squadron/data/templates/slice.yaml`), parsed and carried in the finding record and the review file's frontmatter.
- A loop key, `on_parent_conflict: checkpoint`, and the check it turns on.
- A pause kind, `parent_conflict`, in the run outcome document, with a question built from the tagged findings.
- Resume: the ruling goes to the writer and to later reviews in the same invocation.
- The key set on the design loops of `P4`, `P45` and `P456`.
- `docs/PIPELINES.md` and a CHANGELOG bullet.

Excluded:

- Task breakdown reviews and the tasks loops (`P5`, `P56`, and the tasks loops of `P45` and `P456`). See D3.
- Architecture reviews, code reviews, and the batch pipelines `slices-plan` and `tasks-plan`.
- Deciding which side is right, and editing the parent document. A ruling that the parent is wrong leaves the parent for the Project Manager to change.
- Matching a finding in one round to a finding in another.
- Amoeba answering the new pause kind. Amoeba's `handle_pause` acts only on `agent_question` pauses today (`amoeba/src/amoeba/operations/pause_observed.py:66`), so a `parent_conflict` pause waits for the Project Manager until Amoeba adds it.
- Naming rule files in the review prompt's rules block. The block carries rule text with no file names, so a reviewer can tag a conflict with a project rule only when it can name the rule's file (`CLAUDE.md`, `AGENTS.md`, or a rules file it opened with its tools).

## Dependencies

### Prerequisites

Slice 435, for the dedupe merge that D11 extends. 435 is implemented first. Everything else this slice extends is on main: the loop step, `sq run --resume --instructions` (#249), and the run outcome document.

### Interfaces Required

- `LoopConfig` and its parser (`src/squadron/pipeline/loop_config.py`), the loop step's known keys (`src/squadron/pipeline/steps/loop.py`), and the round loop (`_run_loop_rounds` in `src/squadron/pipeline/executor.py`).
- `ReviewFinding` and `StructuredFinding` (`src/squadron/review/models.py`), the finding tag parser (`src/squadron/review/parsers.py`) and the frontmatter writer (`src/squadron/review/persistence.py`).
- `CheckpointKind` and `checkpoint_document` (`src/squadron/pipeline/run_outcome.py`), and `StepState` (`src/squadron/pipeline/state.py`).
- `OVERRIDE_INSTRUCTIONS` and the control-param pattern of `RESUMED_FROM_HANDOFF` (`src/squadron/pipeline/control_params.py`).
- The findings block a `feedback: review` dispatch is given (`_findings_block` in `src/squadron/pipeline/actions/dispatch.py`).

## Architecture

### Component Structure

| Component | Change |
|---|---|
| `data/templates/slice.yaml` | Tells the reviewer when to add `conflicts-with:` and what to name (D1, D2) |
| `review/parsers.py`, `review/models.py`, `review/persistence.py` | Parse the tag; carry `conflicts_with` on both finding types; write `conflictsWith` to frontmatter |
| `recipes/recipe_merge.py` | A merged recipe review keeps the field on each finding |
| `recipes/dedupe.py` (from 435) | A finding merged from a group takes the tag by D11's rule |
| `pipeline/loop_config.py`, `pipeline/steps/loop.py` | The `on_parent_conflict` key and its one value |
| `pipeline/parent_conflict.py` (new) | Picks the pausing findings from a review result and builds the question. No I/O beyond a file-exists check |
| `pipeline/executor.py` | Calls the check before a round's body and at exhaustion; returns PAUSED |
| `pipeline/state.py`, `pipeline/run_outcome.py` | Record the pause on the step; report kind and question |
| `pipeline/actions/dispatch.py` | The findings block shows the conflicting file |
| `pipeline/actions/review.py` | A review run with resume instructions in scope is given them (D9) |
| `cli/commands/run.py` | Prints the question and the resume command |
| `data/pipelines/P4.yaml`, `P45.yaml`, `P456.yaml` | Set the key on the design loop |

### Data Flow

1. The reviewer writes a FAIL finding and adds `conflicts-with: <file>` under its heading, beside `location:`.
2. The parser sets `conflicts_with` on the finding. The review action carries it into the step's result, and the review file's frontmatter records it.
3. Before the loop starts a revise round, it takes the review that round would revise from. If the loop has `on_parent_conflict: checkpoint` and that review has a pausing finding (D4), the loop returns PAUSED and the step records the question.
4. The run outcome reports `kind: parent_conflict`, the question and the review file. `sq run` prints the question and the resume command, and the on-pause command runs as for any pause.
5. `sq run --resume <id> --instructions "<ruling>"` restarts the loop at the paused round. The check is skipped for that review. The revise dispatch gets the ruling ahead of its prompt, as resume instructions are delivered today, and the findings block names the conflicting file.
6. The review after the revision is given the ruling as decided, and does not report what it decides as a finding.

### State Management

`StepState` gains one optional field for the pause: the question text and the round it was raised on. It defaults to none, so state files written before this slice load unchanged. Nothing else is stored. Squadron keeps no record of rulings; the ruling lives in the resume command's instructions for that invocation and in the document the writer revises (D10).

## Technical Decisions

### D1 — A finding names the file it conflicts with
Status: decided

The tag is a line under the finding heading, `conflicts-with: <path>`, parsed the way `location:` and `category:` are. Its value is the file the document contradicts, relative to the project root. The parser accepts the common variants (`conflicts_with:`, `Conflicts with:`, any case, trailing `:line` or `#anchor`) and treats an empty value, `-` and `none` as absent.

Rejected: a category value. Category says what kind of defect a finding is, the slice template has no category vocabulary, and the pause must not depend on matching a label a model chose from a free list. A field whose presence carries the meaning, with a value that can be checked against the file system, is sturdier.

### D2 — The reviewer tags a contradiction, never an omission
Status: decided

The template tells the reviewer to add the tag when the document states a decision, requirement or rule that contradicts what the named file says, and not when the document only leaves out something the parent requires. An omission is the writer's to fix by adding it. A contradiction is a choice, and someone has to say which side stands.

Both labeled cases are contradictions by this test: 434's D9 decides how the cost bound is handled, against the architecture; 432 decides which flaws count, against the architecture's rule.

The existing `NO_INVENTED_GATES_CRITERION` stays as it is. It stops reviewers asking for confirmation steps inside a document; this tag asks for nothing in the document.

### D3 — Design reviews only
Status: decided

Only the slice template and the design loops change. Every parent conflict labeled in this repository was in a slice design. A task file that contradicts its slice design is the task writer's to fix, since the design is what the task file implements, so pausing there would interrupt the Project Manager with no evidence it is needed. The tag, the key and the check are not specific to designs, so a tasks loop can take the key later if data shows the need.

### D4 — Only a FAIL finding whose named file exists pauses the loop
Status: decided

A finding pauses the loop when all three hold: its severity is FAIL, it has `conflicts_with`, and that path (with any `:line` or `#anchor` removed) is a file under the project root. A tagged finding that fails the file check is logged at WARNING with the value it gave and is treated as an ordinary finding.

CONCERN findings do not pause. The shipped loops accept a CONCERNS verdict when rounds run out, and all the evidence is FAIL findings. The file check is made where the decision is taken, in the loop, so no verified flag is stored on the finding.

### D5 — The loop decides, and only when asked
Status: decided

`on_parent_conflict` is a loop key beside `on_exhaust`, with one value, `checkpoint`. Without the key the loop makes no check and behaves as it does today. Any other value fails pipeline validation. The check lives in the loop because the loop owns the decision to spend a round; a dispatch has no say in that.

Rejected: checking inside the `feedback: review` dispatch. It would cover `sq review --max` and the fix paths too, which nobody asked for, and it would hide a round-level decision inside an action.

### D6 — Pause at first sight, before the revise round
Status: decided

The loop pauses for the first review that has a pausing finding, before the round that would revise from it. The other findings of that review wait with it and are revised in the same round after the resume, so no review is wasted.

Rejected: letting the writer try once and pausing only if the conflict comes back. It needs findings matched across rounds, which squadron does not have (slice 183, dropped 20261129), and in the labeled data all three conflicts came back.

At exhaustion the same check applies to the final review: a loop that would pause as exhausted pauses as `parent_conflict` instead, with `exhausted` still set, so the question is not lost on the last round.

### D7 — The pause has its own kind and a question squadron builds
Status: decided

`CheckpointKind` gains `PARENT_CONFLICT = "parent_conflict"`. `checkpoint_document` fills the existing `question` key from the step's record. The kind is chosen after `usage_limit` and `agent_question` and before `loop_exhausted`.

The question is built from the findings with no model call: the reviewed document, then for each pausing finding its title, the file it conflicts with and its location, then the review file to read for the full text, and the two answers a ruling usually takes (the document changes to agree with the file, or the departure stands).

Amoeba parses an unknown kind into `UnknownKind` and keeps its text (`amoeba/src/amoeba/upstream/squadron/checkpoint_kind.py`), so the new value breaks nothing there.

### D8 — Any resume moves the run on
Status: decided

A resume of a `parent_conflict` pause sets a control param for the restarted loop step only, the way `RESUMED_FROM_HANDOFF` is set and removed (`executor.py`). The loop skips the check for the review it paused on and runs the revise round. This holds whether or not the resume carries instructions:

- With `--instructions`: the round runs with the ruling.
- With no instructions: the round runs as it does today.
- With `--decision accept`: the loop completes as accepted, as it does for any loop pause.

No command leaves the run paused on the same review. A later review in the same loop can pause again on its own findings; the loop's `max` bounds how often.

### D9 — The ruling reaches the reviews that follow
Status: decided

A review that runs while resume instructions are in scope is given them in its prompt, after the rules block, under a heading that says they are the Project Manager's instructions for this revision and that what they decide is not to be reported as a finding. Without this the next review raises the same conflict and the loop pauses again.

This applies to every review run under `--instructions`, not only after a `parent_conflict` pause. A Project Manager who resumes an exhausted loop with "accept the departure in D4" has the same problem today: the writer is told and the reviewer is not. The review file records that the reviewer was given the instructions, with their text.

### D10 — The writer records the ruling; squadron stores none
Status: decided

When a revise round runs with a ruling and the review has tagged findings, the dispatch prompt adds one sentence: record the ruling in the document, as a decision that names the file and the date. That is the durable record. A review in a later invocation is not told about the ruling and may raise the conflict again.

Rejected: a rulings store in run state read by every later review. It adds a format and a lookup for a case nobody has hit yet. Rejected: telling reviewers to skip any conflict the document attributes to a Project Manager ruling. A writer could then silence a finding by claiming a ruling.

### D11 — A merged finding takes the tag only from a FAIL member
Status: decided

435's dedupe turns a group of findings into one, with the highest severity in the group, and copies no other member's fields. This slice adds one rule to that merge: the merged finding has `conflicts_with` when a member whose own severity is FAIL has it. The value is that of the first such member in 435's order (recipe order, then repeat number). A tag on a CONCERN member is not copied; it stays on that member's own finding in the record.

So dedupe cannot change whether a loop pauses: a merged finding pauses exactly when one of its members would have paused alone (D4). When FAIL members name different files, the question names the first; the others are in the record.

Rejected: the tag if any member had it. A CONCERN with the tag merged into an untagged FAIL would then pause a loop that neither finding pauses alone.

## Implementation Details

### API Contracts

Finding tag, in a review's markdown:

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

Run outcome, the `checkpoint` object of a paused run (other keys unchanged):

```json
{ "kind": "parent_conflict", "is_loop": true, "round": 1,
  "review_file": "project-documents/user/reviews/…", "question": "…" }
```

### Database / Storage Schema

- Review file frontmatter: each finding may carry `conflictsWith`. Absent when the finding has no tag.
- Run state: the optional pause record on `StepState` (question, round).

## Integration Points

### Provides to Other Slices

- 435 (repeat and dedupe): this slice adds `conflicts_with` to the finding and extends 435's merge in `recipes/dedupe.py` to carry it by D11's rule. 435 itself does not handle the field.
- Amoeba: a new checkpoint kind with `question` filled. Amoeba can answer it from a project's rules and earlier rulings once it handles the kind.
- Any pipeline author: `on_parent_conflict: checkpoint` works on any loop whose review template asks for the tag.

### Consumes from Other Slices

- 435's dedupe merge (`recipes/dedupe.py`), extended by D11.
- #249's resume with instructions, unchanged.
- The loop collapse and `resolve` step (#287) are untouched: a paused loop has not completed, so neither runs.

## Success Criteria

### Functional Requirements

- A slice review finding with `conflicts-with:` is parsed into `conflicts_with`, in each accepted spelling, and written to the review frontmatter. A parser test uses a review file in the format reviewers produce today.
- A recipe review of a design keeps the field on its merged findings.
- A finding that 435's dedupe merges from a group has the tag when a FAIL member has it, with the first such member's value, and does not have it when only a CONCERN member does. One test for each, and one where two FAIL members name different files.
- A loop with `on_parent_conflict: checkpoint` returns PAUSED before the first round when the review before the loop has a pausing finding, and before a later round when the previous round's review has one. No dispatch runs in the paused round.
- A loop whose final review has a pausing finding pauses as `parent_conflict` with `exhausted` set.
- A FAIL finding whose named file does not exist does not pause the loop, and a WARNING names the finding and the value. A CONCERN finding with the tag does not pause the loop.
- The run outcome for the paused run has `kind: parent_conflict`, the question, the round and the review file. `sq run` prints the question and the resume command.
- Resume with `--instructions`: the revise dispatch prompt has the ruling, the findings block names the conflicting file, and the prompt asks for the ruling to be recorded in the document. The next review's prompt has the ruling, and its review file records that.
- Resume with no instructions runs the round with no ruling text. Resume with `--decision accept` completes the loop as accepted. None of the three pauses again on the same review.
- A loop without the key makes no check: the same run state gives the same result as before this slice.
- `P4`, `P45` and `P456` validate with `--strict` and set the key on their design loop only.

### Technical Requirements

- `ruff format`, `ruff check` and `pyright` are clean; the pipeline and review test suites pass.
- The existing loop tests (`tests/pipeline/test_executor_loop_body.py`, `tests/pipeline/test_resume_paused_loop_contract.py`, `tests/pipeline/test_run_outcome.py`) pass unchanged.
- `docs/PIPELINES.md` describes the key, the tag, the pause and the three ways to resume. CHANGELOG has a user-facing bullet.

### Integration Requirements

- The template is checked on real designs before the slice closes, and the result is recorded in this document:
  - The 434 and 432 designs at the commits of their first reviews, reviewed with `haiku-xhigh`: the finding for each known conflict carries the tag.
  - The 437 and 951 designs at the commits of their first reviews: each tagged finding is read by hand. A wrong tag is fixed in the template text and the four reviews are run again.

### Verification Walkthrough

1. Review a design that has a known contradiction, and read the tag:

   ```bash
   sq review slice 434 --model haiku-xhigh -v
   grep -n "conflictsWith" project-documents/user/reviews/434-review.slice.*.md
   ```

   Expected: one finding with `conflictsWith` naming the 420 architecture document. (Run it on a checkout of the first-review commit; the current 434 design has the conflict resolved.)

2. Run the design pipeline on that checkout and watch it pause:

   ```bash
   sq run P4 434
   ```

   Expected: the run stops before any revise dispatch and prints the question, the review file, and `Answer with: sq run --resume <run-id> --instructions "<answer>"`.

3. Read the pause as a caller would:

   ```bash
   sq runs list --json
   ```

   Expected: the run's `checkpoint` has `"kind": "parent_conflict"` and the same question.

4. Answer and resume:

   ```bash
   sq run --resume <run-id> --instructions "Print the cost bound before the run, as the architecture says."
   ```

   Expected: one revise round runs; the design now records the ruling; the review after it does not raise the conflict, and its review file shows the instructions it was given.

5. The end-to-end test on the fixture project covers steps 2 to 4 with a scripted reviewer, with no model call.

## Risk Assessment

### Technical Risks

- The reviewer tags too freely, and runs that would have finished pause instead. Each wrong tag costs the Project Manager one answer.
- The reviewer never tags, and nothing changes.

### Mitigation Strategies

- D2's contradiction-not-omission test, the FAIL-only rule and the file check narrow what pauses.
- The check on four real designs (Integration Requirements) measures both risks before the slice closes.
- The key is opt-in per loop, so removing one line from a pipeline turns the pause off.

## Implementation Notes

### Development Approach

1. The finding field: template text, parser, models, frontmatter, recipe merge and the dedupe merge (D11), with tests.
2. The loop key and the check module, with unit tests on finding sets.
3. The pause: executor, step state, run outcome, CLI output.
4. The resume: the control param, the findings block, the ruling in review prompts.
5. The three pipelines, the end-to-end fixture test, docs.
6. The check on the four real designs.

### Special Considerations

- The slice template changes for every slice review, in and out of pipelines. The added text is a few lines about one tag; the four-design check is also the evidence that findings are otherwise unchanged in kind.
- After the release that carries this slice, report the new checkpoint kind to Amoeba (`report_release`), so Amoeba can decide whether to answer it.
