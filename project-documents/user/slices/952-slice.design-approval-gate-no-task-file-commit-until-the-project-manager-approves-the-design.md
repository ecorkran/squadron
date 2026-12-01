---
docType: slice-design
slice: design-approval-gate-no-task-file-commit-until-the-project-manager-approves-the-design
project: squadron
parent: project-documents/user/architecture/900-slices.maintenance-and-refactoring.md
dependencies: [172, 173]
interfaces: []
dateCreated: 20261130
dateUpdated: 20261130
status: deferred
---

# Slice Design: Design Approval Gate — No Task File Commit Until the Project Manager Approves the Design

## Overview
A commit that adds a task file is refused until the Project Manager's approval of that slice's design is itself committed. The check is a built-in COMMIT event action, `squadron.design-approval-gate`, run by the existing pre-commit hook. The approval is a dated key in the design's frontmatter, written and committed by one command, `sq approve <slice>`. Implements [issue #407](https://github.com/ecorkran/squadron/issues/407).

## Value
Work stops for the Project Manager after the design, where the decisions are, whether a pipeline or an agent in a session is doing it: both end at a commit. The gate stops drift. It does not stop an agent that runs `sq approve` or writes the key itself, or a commit made with `--no-verify`; those are explicit acts and leave a commit behind.

## Technical Scope
In scope:
- The gate action and its default binding.
- The approval record: frontmatter key `dateApproved` on the slice design.
- `sq approve <slice-index>`: writes the key and commits the design.
- Docs: `docs/EVENTS.md` (built-in bindings table, how to disable), `docs/PIPELINES.md` (D7), `docs/COMMANDS.md` (`sq approve`), CHANGELOG.

Out of scope:
- A pause step in `P45` and `P456` that waits for approval.
- A gate before implementation.
- A per-pipeline switch. Control is per project, through `disable:` in `events.yaml`.
- A slash command. Slash commands are how agents run squadron; approval is the one thing here an agent should not be handed. The Project Manager types `sq approve`, or tells an agent to run it.

## Dependencies
### Prerequisites
- Slice 173 (complete): the COMMIT event, `DEFAULT_BINDINGS`, `disable:` in `events.yaml`, and the pre-commit hook's call to `sq events fire commit` (the hook came from 172; 173 repointed it).

### Interfaces Required
- `CommitContext` (`cwd`, `staged_paths`) from `squadron.events.contexts`.
- `is_under_cf_document_root` from `squadron.events.builtin.document_scope`.
- `split_document`, `update_frontmatter` from `squadron.documents.frontmatter`; `DocType` from `squadron.documents.schema`.
- `SLICES_DIR` from `squadron.review.persistence`; `run_git` from `squadron.review.git_utils`.
- `read_integration_target` and `current_branch`, as `pipeline/actions/commit.py` uses them for its placement check.
- `cf validate frontmatter` accepts keys it does not know (the 951 design carries `turns` and `promptTokens` and validates clean), so `dateApproved` needs no Context Forge change.

## Architecture
### Component Structure
- `squadron/review/design_approval.py` (new), beside `SLICES_DIR` and `run_git`. The one definition of the record, used by the gate and the command:
  - `APPROVAL_KEY = "dateApproved"`.
  - `find_design(cwd, index) -> Path`: the single file matching `{SLICES_DIR}/{index}-slice.*.md`. Raises `DesignLookupError` when there is none or more than one, naming what it found.
  - `committed_approval(cwd, design_path) -> bool`: whether the copy of the design in `HEAD` holds an approval date (D1). Raises `DesignLookupError` when git cannot be run or the frontmatter cannot be read.
  - `record_approval(design_path, today)`: writes the key with `update_frontmatter`.
- `squadron/events/builtin/design_approval_gate.py` (new): `DesignApprovalGateAction`, registered like `ReviewVerdictGateAction` and added to `DEFAULT_BINDINGS` after `squadron.review-verdict-gate`.
- `squadron/cli/commands/approve.py` (new): the `sq approve` command, registered in `squadron/cli/app.py`.

### Data Flow
Gate, per staged path:
1. Skip unless it ends in `.md`, exists on disk, and is under cf's document root.
2. Read its frontmatter. No frontmatter block, or a `docType` other than `tasks`: skip. Frontmatter that cannot be read or parsed: violation (the verdict gate's rule for files under cf's root).
3. Skip if a file at that path exists in `HEAD` (D5).
4. Take the slice index from the digits that open the file name, find the design, and read its approval from `HEAD`.
5. Approved passes. Anything else is a violation.

Violations are collected and returned in one failed `ActionResult`, each logged at WARNING. Several task files for one slice produce one message listing the files.

Command, `sq approve 952`:
1. Refuse unless the current branch is the integration target (the same check the pipeline commit action applies to planning commits), naming both branches.
2. Find the design. If its copy in `HEAD` is already approved, say so and exit 0.
3. If the working copy holds no valid approval date, write `dateApproved: <today>`.
4. `git add` the design and commit that one file as `docs: approve slice design 952`. Print the path and the sha.

### State Management
One frontmatter key on the design, committed. No other state.

## Technical Decisions

### D1 — The approval record is a committed frontmatter key on the design
Status: decided
- The record is `dateApproved: YYYYMMDD` in the slice design's frontmatter. It travels with the design and needs no new file or store. The name follows `dateCreated` and `dateUpdated`, and it is written as an unquoted integer like them.
- The gate reads the key from the design as committed in `HEAD` (`git show HEAD:<path>`), not from the working tree. A key that was written but not committed is not an approval. This makes the approval a commit with an author and a time, and it means a killed or failed `sq approve` cannot leave a half-made approval that passes.
- The value counts when it parses as a calendar date: `YYYYMMDD` as an integer or string, or a YAML date. Empty, `true`, `false`, `pending`, `20261332` and a seven-digit number are not approvals, and the message quotes the value.
- It is never derived from a review verdict. Nothing in the review or pipeline code writes this key.
- A hand-written key that is committed passes. The key is the trust boundary; the gate does not try to tell who wrote it.
- Rejected: a separate approvals file (a second place to look, and it can disagree with the design); reading the working tree (an approval no commit records).

### D2 — `sq approve <slice-index>` is the one action
Status: decided
- It writes the key and commits the design file alone, so other staged files are not swept in.
- The no-op test is "`HEAD` already holds a valid approval". A key left in the working tree by a failed earlier run, or a placeholder such as `dateApproved: pending`, is completed or overwritten and committed, so a retry always ends in the approved state or a non-zero exit.
- An untracked design is added and committed by the same run.
- The commit holds the design as it stands, including any other uncommitted edits. That is the document in front of the Project Manager at the moment of approval. The command prints `git diff --stat` for the file before committing when there are such edits.
- Off the integration target it refuses and changes nothing. An approval on a slice branch would be invisible on the target, where task files are committed.
- `update_frontmatter` also sets `dateUpdated`, so the approval diff shows both keys.
- Exit codes: 0 approved or already approved; 1 for no design or more than one at the index, a wrong branch, unreadable frontmatter, or a failed git command, each with a one-line message.

### D3 — A task file is matched to its design by slice index
Status: decided
- A staged file is a task file when its frontmatter says `docType: tasks`, the same test the verdict gate uses for reviews. The path is not the test.
- Its design is the one file `project-documents/user/slices/{index}-slice.*.md`, where `{index}` is the digits that open the task file's name. Split parts (`-1`, `-2`) share the index and need no special handling.
- Context Forge pairs designs and task files by the same index (`resolve_slice_info`). The gate does not ask cf: it has only a directory and paths, and a glob needs no subprocess. In this repo every one of the 186 task files has exactly one design at its index.
- `_resolve_initiative_file` in `review/persistence.py` does a similar glob and takes the first match with a warning. The gate raises on more than one match instead, because it must not guess which design was approved.
- Rejected: following the task file's `lld:` or `lldReference:` key. Two spellings and two path roots are in use, a hand-written task file may leave it out, and it lets the task file choose which design it is checked against.

### D4 — When the gate cannot determine the answer, the commit is refused
Status: decided
- No design at that index, more than one, a task file name with no leading index, a task file or design whose frontmatter cannot be read (`OSError`, `UnicodeDecodeError`, YAML error, not a mapping): each is a violation with its own message naming the file and what was looked for. None of them surfaces as a bare "raised an exception".
- `run_git` returns `None` when git is missing or times out. The gate refuses with "git could not be run, so the gate cannot tell whether {path} is new".
- A staged path with nothing on disk is a staged deletion and is skipped. A file outside cf's document root is skipped. These, a non-`.md` path, a file with no frontmatter, a `docType` other than `tasks`, and a task file already in `HEAD` are the only passes without a design check.

### D5 — The gate applies only to a task file that is not in `HEAD`
Status: decided
- A task file whose path exists in `HEAD` passes without a look at its design. This lets every existing task file in every project be edited (check-offs, notes, new task groups in a standing fixes file) with no retroactive approval.
- It is asked of git, not of the staging area, so it holds when the gate is fired directly with `sq events fire commit -- <paths>`. The gate first checks that `HEAD` exists (`git rev-parse --verify -q HEAD`). With no commits, no file is in `HEAD` and no design is approved in `HEAD`, so a first commit that includes a task file is refused; the design and its approval are committed first.
- What it does not exempt, and what the CHANGELOG tells a project to expect on upgrade:
  - The first task file for a design written before the upgrade is refused until `sq approve`. The date recorded is the day the command ran.
  - A new split part beside a committed `-1` is refused if the design was never approved.
  - A renamed task file is a new path and is treated as a new file.
  - A project creating its standing fixes file (990) for the first time approves 990 once.
- There is no exemption key. `review: none` was considered for 990 and rejected: four feature designs in this repo carry it (361, 363, 364, 906), and it means "no review", which is not approval.
- Rejected: a cutoff date or version in config (a magic default); exempting by `status` (agents set it routinely); exempting index 990 by number.

### D6 — An edit to an approved design does not void the approval
Status: decided
- Approved designs are edited as a matter of course: squadron stamps usage keys into the frontmatter, `status` moves to `complete`, and the walkthrough is rewritten at the end of implementation. A content hash would void the approval on every one of those.
- The approval commit holds the design as approved. If a design changes enough to need a new decision, the Project Manager deletes the key.
- A rewrite that drops the key (a revise pass that regenerates the frontmatter) removes the approval, and the next new task file is refused. That is the safe direction; the answer is to approve again.

### D7 — Refusal message and what the pipeline docs say
Status: decided
- One message per slice:
  `slice {index}: the design {design path} has no committed approval, so {task file(s)} cannot be committed. Approval is the Project Manager's to give: sq approve {index}. Do not approve a design yourself.`
- `docs/PIPELINES.md` says: with the gate on, run `P4`, then `sq approve <index>`, then `P5`. `P5`, `P45`, `P56` and `P456` are all refused at the tasks commit while the design is unapproved; `P45` and `P456` always are, because nothing approves between their design and tasks steps. The refused run is `failed`; after `sq approve`, `sq run --resume <run-id>` continues it. Implementation confirms on one real run that the resumed run commits the task file the failed commit left staged, and the docs state what was seen.

### Patterns and Conventions
- File reads and git calls are synchronous, so `execute` runs the whole check through `asyncio.to_thread`. `ReviewVerdictGateAction` reads inline; that is the gap slice 933's code review (F002) corrected, and it is not copied here.
- The key name is a constant in `design_approval.py` and is referenced from there.

## Integration Points
### Provides to Other Slices
- Nothing yet. A later pipeline pause step would read `committed_approval`.

### Consumes from Other Slices
- 173's dispatcher runs the action; a timeout or an unexpected exception is a failed outcome and refuses the commit.
- A project that has not installed squadron's commit hook is not covered.

## Success Criteria
### Functional Requirements
- A commit that adds a task file for a slice whose design has no approval in `HEAD` is refused with the D7 message.
- After `sq approve <index>`, the same commit succeeds.
- A commit that changes a task file already in `HEAD` succeeds whatever the design says.
- `disable: [squadron.design-approval-gate]` in `events.yaml` turns the gate off; `sq events list` shows it under `disabled`.
- `sq approve` commits only the design, refuses off the integration target, and exits 0 without a commit when `HEAD` is already approved.

### Technical Requirements
- Tests use a real temporary git repository, with task and design files copied from this repo as fixtures (one `lld:` task file, one `lldReference:` task file, one split pair).
- One test asserts a refusal is logged at WARNING.
- `ruff format`, `ruff check`, `pyright` zero errors.

### Integration Requirements
- `sq events fire commit` reports the new action beside the two existing gates.
- No existing test changes except those that count or list the default bindings.

### Verification Walkthrough
Run from the squadron repo root. `sq approve` and the gate do not exist until this slice is implemented. The gate is driven with `sq events fire commit`, which is what the hook runs, so no hook setup is needed.

1. The gate is bound: `sq events list` shows `squadron.design-approval-gate  (built-in)` under `commit`.
2. An existing task file passes:
   ```bash
   sq events fire commit -- project-documents/user/tasks/951-tasks.implement-dispatch-context-ceiling-rotate-the-session-before-the-window-fills.md
   ```
   `squadron.design-approval-gate: ok`, exit 0.
3. A new task file is refused, then approved. Copy the 951 design and task file to a free index (`cp`, new names with that index), commit the design copy, then:
   ```bash
   sq events fire commit -- project-documents/user/tasks/<index>-tasks.<name>.md    # D7 message, exit 1
   sq approve <index>                                                               # prints the sha
   sq events fire commit -- project-documents/user/tasks/<index>-tasks.<name>.md    # ok, exit 0
   ```
   Remove the copies and reset the two commits afterwards.

### Test Cases
Gate:
- `DEFAULT_BINDINGS` contains `squadron.design-approval-gate` for COMMIT.
- New task file, design in `HEAD` has no `dateApproved`: refused.
- New task file, `HEAD` design has `dateApproved: 20261130` (integer), `"20261130"` (string), `2026-11-30` (YAML date): passes.
- `dateApproved:` empty, `true`, `false`, `pending`, `20261332`, `2026113`: refused, message quotes the value.
- Key in the working tree, absent from `HEAD`: refused.
- Task file already in `HEAD`, design unapproved: passes.
- New split part beside a committed `-1`, design approved: passes. Same, design never approved: refused.
- Two new split parts for one unapproved slice: refused once, both files named.
- Renamed task file, design unapproved: refused.
- Repository with no commits: refused, message says the design has no committed approval.
- No design at the index; two designs at the index; task file name with no leading index: each refused with its own message.
- Design frontmatter unparseable; task file frontmatter unparseable under cf's root: refused.
- Design has `review: none` and no approval: refused.
- Staged deletion of a task file; a `docType: review` file named `952-review.tasks.…md`; a task file outside `project-documents/user`: skipped.
- `run_git` returns `None`: refused with the "git could not be run" message.

`sq approve`:
- Unapproved design: key written as an unquoted integer, one commit holding only the design, other staged files left staged.
- `HEAD` already approved: no commit, exit 0.
- Key in the working tree but not in `HEAD`: committed.
- `dateApproved: pending`: overwritten and committed.
- Untracked design: added and committed.
- Not on the integration target: exit 1, file unchanged.
- No design at the index: exit 1.

## Implementation Notes
### Development Approach
1. `design_approval.py` with its tests.
2. The gate action, its binding, and its tests.
3. `sq approve` and its tests.
4. Docs and CHANGELOG, with the one real resume run D7 asks for.

### Special Considerations
- This slice's own task file is committed before the gate exists, so it is not gated.
- Other projects meet the gate when they upgrade. The CHANGELOG entry says what it refuses, the upgrade cases in D5, how to approve, and how to disable it.
