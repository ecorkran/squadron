---
docType: tasks
slice: overview-command
project: squadron
lld: user/slices/365-slice.overview-command.md
dependencies:
- 361
- 440
- 480
projectState: '0.26.16 is released; two fixes (#473, #417) are unreleased on main. Slices 361, 440 and 480
  have shipped. The design is committed and every decision in it is decided.'
dateCreated: 20261231
dateUpdated: 20261231
status: complete
turns: 28
promptTokens: 1185804
cachedTokens: 1038242
cacheWriteTokens: 147540
completionTokens: 23116
durationSeconds: 199.0
costUsd: 1.850749
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-6:
    rounds: 1
    costUsd: 1.8507490999999998
    completionTokens: 23116
---

# Tasks: Overview Command

## Context Summary

- Working on slice **365, overview command**, in initiative 360 (document intelligence).
- Delivers `/sq:overview` and its Codex twin `$sq-overview`: an instruction that reads a project's plan, and
  its concept if there is one, and writes an overview for readers who do not build the project. Also its
  capability entry, README section (#247) and one sentence in the onboarding `handoff` step.
- **Almost everything here is Markdown.** No Python under `src/` changes. `sq install-commands` already
  copies both command trees.
- "LLD" below is the slice design. D1 to D11 are its decisions. Read them before Task 1: the tasks point at
  them and do not repeat them.
- The two command files hold the same text after the first line of one and the title of the other. Every later change to the
  instruction is made in both.
- Next planned slice: none in initiative 360. This is its last one.

### Verified in the code (20261231, `main` at `1a648bd8f`)

| Claim | Where |
|---|---|
| A shipped command without a capability entry or a twin fails the tests, so Tasks 1 to 6 share one commit | `tests/docs/test_capability_texts.py`, `tests/cli/test_install_commands.py` |
| The `does` sentence must be whole on the first non-blank line of the Claude file, and in the twin's `description` | `tests/docs/capability_texts.py` |
| A Codex skill may not contain `$ARGUMENTS`, `$1` or `$2` | `test_no_agents_skill_uses_claude_argument_substitution` |
| A test pins the words "Then run the command that `next.handoff` names" in the `handoff` step | `tests/cli/test_command_gate_text.py` |
| `docs/AGENT-OVERVIEW.md` has 1313 words; the limit is 1330 | `tests/docs/test_agent_overview_page.py` |
| Both capability sentences are 97 characters; the limit is 100 | `src/squadron/capabilities.py` |
| `user/analysis/` holds 940 to 945, so the next index is 946 | the directory |
| The MCP server's instructions name only some capabilities, so the new entry does not change them | `src/squadron/mcp_server/instructions.py` |

### Decisions made in this breakdown (the LLD is updated to match)

- The message for "no usable plan" names `/sq:onboard`, which is `$sq-onboard` in Codex. Both files write
  "`/sq:onboard` (Codex: `$sq-onboard`)", because D8 allows no other difference between them.
- The instruction holds D3's table with `Heading` as the first column header. The test reads the nine
  headings from there.
- The LLD's Test Cases that its walkthrough did not reach are now walkthrough step 5b, with seven more
  scratch projects.

### Existing tests

Mechanical updates (a pinned set, count, limit or text) are made in the task that causes them. A test changes
what it asserts only where a named decision of the LLD reverses the behavior it pins, and the implementer
notes that test under the task. Known mechanical updates: `EXPECTED_FILES` in
`tests/cli/test_install_commands.py`, `_EXPECTED_NAMES` in `tests/test_capabilities.py`, `_MAX_WORDS` in
`tests/docs/test_agent_overview_page.py`.

## Task 1 — The Claude command

Effort: 3/5. Create `commands/sq/overview.md`. It must work alone: it refers to no other command file (D1).

- [x] **1.1 Opening**
  - [x] The first line is the entry's `does` sentence from the LLD, word for word. There is no frontmatter (D9)
  - [x] The next paragraph says that `sq overview` is another command, which prints what squadron does (D2),
        and to write the document only when the user asked for one (D9)
- [x] **1.2 Input.** A `##` section: the command takes no arguments; text typed after it is not used, and the
      reply says so. The file does not contain `$ARGUMENTS`
- [x] **1.3 Finding the plan** (D4, D10, "Interfaces Required")
  - [x] An initiative plan is always used when there is one, and the slice plans are then not read. Without one,
        every `{nnn}-slices.*.md` is read, and the `parent` architecture of each
  - [x] The three stops, each with what its message says. Nothing is written before a stop
  - [x] Where the project's name comes from, and that a concept under another name is not read but is reported
- [x] **1.4 The nine sections** (D3)
  - [x] D3's table, with the column headers `Heading`, `Source` and `When the source has nothing`, and the nine
        headings in order
  - [x] The rules under the table: empty means absent, headings match by key word, Roadmap as themes, what a
        benefit is, notes about the plan are not risks
  - [x] The marker on a line of its own, exactly as `commands/analysis/understand.md` defines it. It names the
        input in words. The command never fills a gap itself
- [x] **1.5 How far the work is**
  - [x] D5's table and its rules: first word only; the checkbox is not progress for an initiative; a ticked
        initiative that says `not_started` is planned, and is listed in the provenance block and the reply
  - [x] D10's table and its rules for a project without an initiative plan: ticked, `retroactive`, unticked,
        dropped, Future Work, grouping into themes, open questions of the architecture
- [x] **1.6 Wording** (D6): what is removed, what stays, and how an `[INFERRED]` claim is worded
- [x] **1.7 What is not read** (D7), with the reasons
- [x] **1.8 Writing and replying** ("The output document")
  - [x] The path, the index rule, and the second look at `{index}-*` directly before writing
  - [x] The frontmatter. `model` is the id of the model that writes the document, or `unknown` when it cannot tell
  - [x] The `## Provenance` section with all nine lines, placed under the title and before Purpose. The Section
        sourcing line says how many open questions were left out (D10)
  - [x] The reply gives the path and every marker. If the write fails, it gives the error and no path
  - [x] The plan and the concept are never changed, and there is no confirmation step
  - Decided (two cases the LLD left open, now in D4): with slice plans that have no `project` field, the name is
    the root directory's and the reply says so; an architecture that is missing or unreadable does not stop the run.

## Task 2 — The Codex twin

Effort: 1/5. Create `commands/agents/sq-overview/SKILL.md`.

- [x] Frontmatter: `name: sq-overview`, and a `description` that starts with the `does` sentence and says to use
      it when the user asks (D2, D9)
- [x] An H1 `# sq overview`, then the whole text of Task 1 after its first line, the paragraph of 1.1 included.
      The only difference is `$sq-overview` for `/sq:overview`. Line wrapping may differ

## Task 3 — Capability entry and its sentences

Effort: 1/5. The entry's text is in the LLD, "The capability entry".

- [x] **3.1** `src/squadron/data/capabilities.toml`: `describe-project`, directly after `onboard-project`
- [x] **3.2** `README.md`, under `## What Squadron does`: a bullet **Describe a project** (`/sq:overview`) with
      the `does` sentence, directly after **Set up a project**. No link to the section of Task 10, which does
      not exist yet
- [x] **3.3** `docs/AGENT-OVERVIEW.md`: a paragraph **Describe a project.** with both sentences, then the bullet
      ``- `/sq:overview`: only inside a session``. They go after the two bullets of **Set up a project.** and before
      **Report usage.**
- [x] **3.4** `tests/test_capabilities.py`: `describe-project` in `_EXPECTED_NAMES`, after `onboard-project`
- [x] **3.5** `tests/docs/test_agent_overview_page.py`: `_MAX_WORDS` is 1380
- [x] **3.6** `tests/cli/test_install_commands.py`: `overview.md` in `EXPECTED_FILES`
- [x] **3.7 Success:** `uv run pytest tests/test_capabilities.py tests/docs tests/cli/test_install_commands.py
      tests/cli/test_overview.py tests/mcp_server -q` passes
  - Ran it: 358 passed, with the tests of Task 4 included.

## Task 4 — Tests that keep the two files together

Effort: 2/5. Create `tests/cli/test_overview_surfaces.py` (D8). Follow the style of
`tests/cli/test_onboard_surfaces.py`.

- [x] The Claude file after its first line, and the Codex file after its `# ` title, have the same text, with
      whitespace collapsed and `$sq-overview` read as `/sq:overview`
- [x] The Claude file has no `$sq-overview`, and the Codex file has no `/sq:overview`
- [x] The Codex file's `description` has the words "when the user asks"
- [x] The first column of the first table whose first header is `Heading` is exactly the nine headings of D3, in
      order, in both files. The nine names are written once in the test
- [x] The marker line is in both files and in `commands/analysis/understand.md`. It is written once in the test
- [x] Success: the tests pass. Change one word in the twin and see the first test fail, then change it back
  - Ran `tests/cli/test_overview_surfaces.py`: 8 passed. With words changed in the twin,
    `test_both_files_hold_the_same_instruction` failed; the twin was put back.

## Task 5 — The onboarding sentence

Effort: 1/5. In the `### Step: handoff` section of `commands/sq/onboard.md` and
`commands/agents/sq-onboard/SKILL.md` (D11).

- [x] A sentence before the paragraph that starts "Print the `notices`": if you did the `adopt` step in this run,
      tell the user that the overview command can now write an overview for people outside the project, and do
      not start it. The Claude file names `/sq:overview`, the Codex file `$sq-overview`
- [x] The rest of the section is unchanged, including the text pinned by `tests/cli/test_command_gate_text.py`

## Task 6 — Test of the onboarding sentence

Effort: 1/5.

- [x] `tests/cli/test_onboard_surfaces.py`: in the `handoff` section only, each file names its own form of the
      overview command and the `adopt` step, and says not to start it. Compare with whitespace collapsed
- [x] `uv run pytest tests/cli tests/docs tests/skills tests/test_capabilities.py tests/mcp_server -q` passes
  - Ran it with `-n auto`, and again at close-out: 3086 passed both times.
- [x] `uv run ruff format --check .`, `uv run ruff check .` and `uv run pyright` are clean
  - Ran them, and again at close-out: 1896 files formatted, all checks passed, 0 errors.
- [x] `git status --short` lists nothing under `src/squadron/cli` or `src/squadron/skills`
  - Ran it: nothing listed. `git diff main --stat -- src` has only `capabilities.toml`.

**Commit**: `feat: add /sq:overview, an overview of a project for outsiders`

## Task 7 — Walkthrough, steps 1 to 4

Effort: 3/5. Follow the LLD's Verification Walkthrough. It uses the working tree, so no commit is needed first.

Rules for Tasks 7 to 9:

- Everything is under one `/tmp/sq-365.*` directory. Save the definitions of step 1 to `env.sh` there and source
  it in every shell call. If a run was stopped partway, continue with that directory, or delete it as step 7 does
  and start again.
- A model run can take longer than the shell's default limit: give it ten minutes, or run it in the background.
- When a document is wrong, change the instruction in **both** command files and run
  `tests/cli/test_overview_surfaces.py`. Then delete that project's document and repeat the step. An answer that is worded differently but obeys the rules is not a failure.
- After a change to the instruction, repeat the earlier steps that the changed rule affects.
- Each project runs its own installed copy. Before every repeated run, in any project, run `install` for it again.
- Note under each step what was found and what was changed.

- [x] **7.1 Step 1, installs.** Each install lists `sq/overview.md`. Over release 0.26.16 the count is 0 before and
      the file is listed after, and the user's own file is still there
  - Found: as described. Nothing changed.
- [x] **7.2 Step 2, two stops.** `noplan` and `empty` give their messages and write nothing
  - Found: both messages right, nothing written, no directory made. Nothing changed.
- [x] **7.3 Step 3, `thin`**
  - [x] Write its plan and concept as the LLD describes
  - [x] The headings, the markers and the wording of the inferred claim are as the LLD says. The marker under
        Problem names the expected heading. Every marker in the body is in the provenance block
  - Found: as described, 5 markers. Run again after the Approach rule of 7.4; still right.
- [x] **7.4 Step 4, `full`, twice**
  - [x] Write its plan and concept as the LLD describes. The `complete` initiative is written `complete.`
  - [x] No marker, two documents (940 and 941), every checksum `OK`, and the ticked `not_started` initiative is
        planned and listed under "Statuses to check"
  - Found: one document said in Approach that farms see delivery routes, which are only planned. Changed: Approach
    now words as intended whatever the plan does not call done (added to D3).
  - Found: one run ended on "my report comes next", without the path. Changed: the Reply section says that the
    message after the write is the whole reply. Both documents and replies are right after the changes.

**Commit**: `docs: record walkthrough steps 1 to 4 of the overview command`

In Tasks 7 to 9, a commit that also changes the instruction has the type `fix:` and says what it corrects.

## Task 8 — Walkthrough, steps 5 and 5b

Effort: 3/5.

- [x] **8.1 Step 5, an adopted project**
  - [x] Copy the planning documents of `../tank-game-onboard`. That checkout itself is not changed
  - [x] Status, Roadmap, Risks and the provenance block are as the LLD says, and `leaks` and the `grep` print nothing
  - If the checkout is missing, write `BLOCKED:` here with its path (access the agent does not have), leave 8.1 open and
    go on with 8.2. A project written by hand does not replace it.
  - Found: as described. Nothing changed. The comprehension analysis was not opened.
- [x] **8.2 Step 5b, `edges`:** write the fixture, run it with the extra text, and check each expected result
  - Found: as described; the slice plan was not opened. Nothing changed.
- [x] **8.3 Step 5b, `slices`:** write the fixture with the plans `100-slices.*.md` and `200-slices.*.md`. Copy it to
      `badslices` before running it. One document covers both plans, and the `⏪` slice is dropped
  - Found: as described. Nothing changed.
- [x] **8.4 Step 5b, `badslices`, `badplan`, `twoplans`, `badconcept`, `nowrite`:** write the last four fixtures as the LLD
      describes, then set the permissions. Each reply is as the LLD says, and none leaves a document
  - Found: all five replies right, no document from any. Nothing changed.
- [x] **8.5** Every line of the LLD's Test Cases was seen in a step of Tasks 7 or 8. Note the step beside each line in the
      LLD
- [x] **8.6** `uv run pytest tests/cli tests/docs -q` passes
  - Ran it with `-n auto`: 2701 passed.

**Commit**: `docs: record walkthrough steps 5 and 5b of the overview command`

## Task 9 — Squadron's own plan, and step 6

Effort: 2/5.

- [x] **9.1** In `project-documents/user/project-guides/001-initiative-plan.squadron.md`, initiatives 380, 400, 420 and
      440 say `Status: complete.` where they said `Status: not_started.`. Update `dateUpdated`. Change nothing else
  - [x] Each one's `{nnn}-slices.*.md` in `user/architecture/` has `status: complete`
  - [x] `cf validate frontmatter` on the plan reports no inconsistencies
    - Ran it at verification: "No inconsistencies found (1 file checked)", exit 0.

**Commit**: `docs: correct the status of four shipped initiatives`

The commit comes first because step 6 clones the repository, and a clone has only commits.

- [x] **9.2 Step 6, squadron in a clone**
  - [x] The document has the next free index, the files read include nothing that D7 excludes, and `leaks` prints
        nothing
  - [x] Status agrees with the plan for every initiative, one at a time. Skill Pack Infrastructure has a marker
  - [x] One claim each from Benefits, Scope and Roadmap has text behind it in the plan
  - Found: as described, `946-analysis.overview.md`. Nothing changed.
- [x] **9.3** `cf validate frontmatter` passes on a copy inside the repository, and `git status --short` does not list the
      copy afterwards
  - Ran it: "No inconsistencies found (1 file checked)", and `git status --short` was empty afterwards.
  - If a stopped run left a copy, compare it with the clone's document, delete it when they are the same, and repeat.
- [x] **9.4** If the instruction changed, `uv run pytest tests/cli tests/docs -q` passes
  - The instruction did not change in this task. The last change was in Task 7, and the tests passed after it (8.6).
- [x] **9.5** Replace the LLD's Verification Walkthrough with the steps as they were run: real commands, real output, and
      no "Draft" line. The fixtures of steps 3, 4 and 5b are described well enough to write again
- [x] **9.6** Make the scratch directory writable and delete it, as step 7 does. `ls -d /tmp/sq-365.*` finds nothing
  - Looked again at close-out: no `/tmp/sq-365.*` directory.

**Commit**: `docs: record the walkthrough of /sq:overview on squadron`

## Task 10 — README section and changelog

Effort: 1/5.

- [x] **10.1** `README.md`: a section `## Project overviews`, directly before `## Exit codes`, with everything the LLD's
      "The README section" lists: both forms of the command, what it reads, where it writes, that gaps are marked and
      not filled, that it needs no knowledge graph or plugin, and that `sq overview` is another command
  - [x] It says that an existing install gets the command with `sq install-commands`, and Codex with
        `sq install-commands --ide codex`
- [x] **10.2** `CHANGELOG.md`, Unreleased: an `### Added` heading above `### Fixed`, with one bullet on the command that
      also gives both install commands and names #247
- [x] **10.3** `uv run pytest tests/docs tests/cli/test_install_commands.py -q` passes
  - Ran it with `-n auto`: 135 passed.

**Commit**: `docs: describe /sq:overview in the README`, with `Fixes #247` in the body

## Task 11 — Final check

Effort: 1/5.

- [x] The full suite passes with `scripts/test-parallel`; `uv run ruff format --check .`, `uv run ruff check .` and
      `uv run pyright` are clean
  - Ran it at `067aa2ee1`: 15892 passed and 20 skipped, then 20 timing tests passed. ruff clean, pyright 0 errors.
    Only documents changed after that commit.
- [x] `git diff main --stat` shows no change under `src/` except `src/squadron/data/capabilities.toml`
  - Ran it: `capabilities.toml` is the only file under `src/`.
- [x] Each of the LLD's success criteria was verified by a task above. Name the task beside each criterion in the LLD
- [x] `DEVLOG.md` has an entry with what was delivered and what the walkthrough changed

Decided: `cf check --fix` also set the dropped initiative 200 from `deprecated` to `complete`, in its architecture and
its slice plan. Both were put back. Only its check-off of slice 365 in the slice plan was kept.

**Commit**: `docs: close out slice 365 implementation`
