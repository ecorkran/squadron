---
docType: slice-design
slice: overview-command
project: squadron
parent: user/architecture/360-slices.document-intelligence.md
dependencies: [361, 440, 480]
interfaces: []
dateCreated: 20260824
dateUpdated: 20261231
status: complete
turns: 24
promptTokens: 878089
cachedTokens: 768532
cacheWriteTokens: 109537
completionTokens: 10908
durationSeconds: 107.0
costUsd: 1.248627
usageRounds: 1
pricedRounds: 1
usageByModel:
  claude-opus-5-6:
    rounds: 1
    costUsd: 1.2486270999999998
    completionTokens: 10908
---

# Slice Design: Overview Command

## Overview

`/sq:overview` (Codex: `$sq-overview`) reads a project's plan, and its concept if there is one, and
writes an overview for a reader who does not build the project: what it is, who it is for,
what is done and what comes next. It is Capability 2 of `360-arch.document-intelligence.md`.

The plan is the initiative plan or, on a project without one, its slice plans. `sq onboard` adopts
existing code without writing an initiative plan, so an adopted project has only a slice plan (D10).

Every field of the document is either taken from a named source or is a marker that says what is
missing. The command never fills a gap itself.

## Value

**The user.** The first document squadron produces that can go to a client, a manager or a colleague.
The markers tell the author which planning input to fill in first.

**The reader.** Progress is not overstated, and nothing in the document is made up.

## Technical Scope

### Included

- `commands/sq/overview.md` and its Codex twin `commands/agents/sq-overview/SKILL.md`.
- A capability entry in `src/squadron/data/capabilities.toml`, and its sentences in `README.md` and
  `docs/AGENT-OVERVIEW.md`.
- A README section on the command, which closes #247, and a CHANGELOG bullet. Both say that an existing
  install gets the command with `sq install-commands`, and Codex with `sq install-commands --ide codex`.
- One sentence in the `handoff` step of `/sq:onboard` and `$sq-onboard`: after an adoption, it says that
  `/sq:overview` can now write a document for people outside the project (D11).
- Tests: the two command files agree, the shared conventions agree with `understand.md`, and the
  existing lists and the page's word limit are updated.
- The `Status:` of initiatives 380, 400, 420 and 440 in `001-initiative-plan.squadron.md`. All four
  say `not_started`, but their slice plans are `complete`, so an overview of squadron would call
  shipped work planned.

### Excluded

- Python under `src/`. The installer already copies both command trees.
- An MCP tool, a `sq` subcommand and a pipeline step. The architecture excludes the last one.
- Emphasis per audience (Future Work 1 of the slice plan) and output other than Markdown.
- Reading the knowledge graph or anything written from it (D7).

## Dependencies

### Prerequisites

All have shipped: the gap marker of `understand.md` (slice 361), what an adoption leaves and the `handoff`
step (440), the capability catalog (480), `sq install-commands` and the twin rule (925). If 361's marker is
ever changed, the test of D8 fails until this command follows.

### Interfaces Required

| Input, under `project-documents/user/project-guides/` | Required | Format owned by |
|---|---|---|
| `001-initiative-plan.{project}.md` | One of the two plans | `guide.ai-project.001-initiative-plan` |
| `../architecture/{nnn}-slices.*.md`, every one, and the `parent` architecture each names | Read only without an initiative plan | `guide.ai-project.003-slice-planning`; for adopted code, `guide.ai-project.brownfield-adoption` |
| `000-concept.{project}.md` | No | `guide.ai-project.000-concept` |

## Architecture

### Component Structure

| File | Change |
|---|---|
| `commands/sq/overview.md` | New: the whole instruction |
| `commands/agents/sq-overview/SKILL.md` | New: the same instruction, with Codex frontmatter (D2) |
| `commands/sq/onboard.md`, `commands/agents/sq-onboard/SKILL.md` | The sentence of D11 |
| `src/squadron/data/capabilities.toml` | One entry |
| `README.md` | The entry's `does` sentence, under `## What Squadron does`; a section on the command |
| `docs/AGENT-OVERVIEW.md` | Both sentences of the entry, and a bullet that names `/sq:overview` |
| `tests/cli/test_overview_surfaces.py` | New: D8 |
| `tests/cli/test_onboard_surfaces.py` | Both files name the overview command in `handoff` |
| `tests/cli/test_install_commands.py` | `overview.md` in the expected files |
| `tests/test_capabilities.py` | `describe-project` in the expected names |
| `tests/docs/test_agent_overview_page.py` | The word limit |

### Data Flow

Find the plan, read its initiatives or slices, read the concept if there is one, fill the nine fields in
order, apply the translation rules, write the document, and reply with its path and its markers. A stop (D4)
comes before anything is written. There is no confirmation step: a run only adds a new file, so an unwanted
one costs a deletion.

## Technical Decisions

### D1 — One self-contained instruction, in both command files
Status: decided

- `overview.md` does not refer to `commands/analysis/understand.md`, which has the same conventions
  for markers and provenance. A Codex install does not have that file, and a Claude user can delete it.
- The Codex twin holds the full text too, because a Codex install has no Claude command files.
- The copies are kept in step by a test (D8), not by a manual comparison.
- Rejected: a shared fragment that all three files read. It needs a file that both installs deliver,
  which is a change to the installer.

### D2 — The name stays `/sq:overview`, beside `sq overview`
Status: decided

`sq overview` prints a page about squadron for agents. `/sq:overview` writes a document about the
user's project. The architecture chose the name.

- The first line of `overview.md` is the entry's `does` sentence, word for word. The twin's frontmatter
  has `name: sq-overview` and a `description` that starts with the same sentence. The capability tests
  require both.
- The paragraph after it, in both files, says that `sq overview` is another command, which prints what
  squadron does. The README section says the same in one sentence.

Rejected: a new name for either one. `sq overview` is in `sq --help`, the README and the MCP server's
instructions.

### D3 — Where each field comes from
Status: decided

The document has these nine `##` sections, with these headings, in this order. The table is for a project
with an initiative plan; D10 says what changes without one.

| Heading | Source | When the source has nothing |
|---|---|---|
| Purpose | Concept, Overview | One paragraph on what the plan's initiatives build together. It says it was drawn from the plan, and claims nothing about why or for whom |
| Problem | Concept, Problem & Motivation | Marker |
| Audience | Concept, Target Users | Marker |
| Approach | Concept, Solution Approach | Marker |
| Benefits | Plan, initiative descriptions | Marker |
| Scope | Included: the plan's initiatives. Excluded: non-goals the plan states, and deferred and dropped initiatives | Marker for the excluded half |
| Status | Plan, `Status:` of each initiative (D5) | Marker per initiative, or one for all when none has a status |
| Roadmap | Plan, initiatives whose `Status:` is `not_started` or `in_progress`, in dependency order | With no dependencies stated: plan order, and a sentence that says so. With no such initiative: a sentence that no further work is planned, or a marker if any initiative has no usable status |
| Risks and Open Questions | Plan, risks and open questions stated in the Notes or the entries | Marker |

- **Empty means absent.** A section with only a heading, unfilled template text such as
  `[One-sentence description ...]`, or only a `[GAP: ...]` marker counts as having nothing.
- **Headings match by key word,** ignoring case, numbering and level: Overview; Problem or
  Motivation; Users or Audience; Solution. In an architecture, only Open Questions counts (D10).
  "Approach" alone is not a key word, because the concept
  template also has a "Development Approach". When nothing matches, the marker names the heading that was
  expected.
- **Roadmap is a few themes in order,** not a list of every initiative.
- **Approach** is worded as intended, except where the plan says that a part is done. The concept describes
  the finished product, so its sentences in the present tense would overstate progress.
- **Benefits** say what someone can now do or no longer has to do. An entry with only a title supports
  no benefit.
- **Notes about the plan itself** are not risks: its template text, its history, and how its entries were
  numbered, split or moved.

The marker is the one `understand.md` defines, and both halves are required:

```
[GAP: {what is missing} — {which input would supply it}]
```

It names the input in words ("the concept's Target Users section"), not by file name.

### D4 — Three stops
Status: decided

- **No usable plan.** With neither an initiative plan nor a slice plan, the message names both expected
  paths, and says that Phase 1 of the process guide writes the first and that `/sq:onboard` sets up a
  project with existing code. Both command files write that name as "`/sq:onboard` (Codex:
  `$sq-onboard`)", so their text stays the same (D8). A plan that cannot be read is named; the command does not go on to the
  other kind, and an unreadable slice plan stops the run even when others can be read. Several initiative plans are listed. Several slice plans are normal, and all are read.
- **No initiatives in the plan, or no slices in any slice plan.** Most fields come from them. The message
  says what was expected and what the file has instead.
- **A concept that cannot be read.** The message names its path. Markers would tell the reader that the
  concept says nothing.

The project's name is the plan's `project:` field, or the name in the initiative plan's file name if the
field is absent. When no slice plan has the field, it is the name of the root directory, and the reply says
so. The concept is `000-concept.{project}.md`. A concept under another name is not read, and the
reply says so.

An architecture that is missing or cannot be read does not stop the run, because only its open questions are
used. The Section sourcing line and the reply say so.

Everything else produces a document. A document full of markers is a valid result.

### D5 — `Status:` alone says how far an initiative is
Status: decided

The checkbox is not read as progress. The initiative plan guide ticks it when an initiative's
*architecture and slice plan* are complete, so a ticked box can stand beside work that has not begun.

| `Status:` | In the document |
|---|---|
| `complete` | Done |
| `in_progress` | Under way |
| `not_started` | Planned |
| `deferred` | Set aside for later; not in Roadmap |
| `deprecated` | Dropped; only in Scope, as excluded |
| Missing, or any other word | Marker |

Only the first word after `Status:` counts, ignoring case and a period or comma after it.

This table is for initiatives. For slices the checkbox does count (D10).

A ticked initiative that says `not_started` is described as planned. The provenance block and the
reply list it, because its status may be out of date. The command never changes the plan.

### D6 — Plain words, the project's own terms
Status: decided

- **Process vocabulary goes:** initiative and slice numbers, phase numbers, frontmatter field names
  and raw status values. An initiative appears by its title without the number, or in plainer words
  when the title would mean nothing to an outsider. The provenance block then names the title.
- **Traces of the code go:** commit hashes, file paths and function names. A slice plan written by an
  adoption is full of them.
- **The product's vocabulary stays.** An overview of squadron may say "pipeline" and "review".
- **Uncertainty survives.** A concept written by `/sq:analysis understand concept` marks some
  sentences `[INFERRED]`. The overview words such a claim as unconfirmed, drops the marker, and lists
  the claim in the provenance block. The document itself contains no `[INFERRED]`.

### D7 — Only planning documents are read
Status: decided

The command does not read the knowledge graph, comprehension analyses or initiative candidates, even
when they exist. The first two describe code, not intent. Candidates are suggestions nobody has
adopted, and would appear as the project's roadmap. The instruction gives these reasons.

An inherited project still gets a good overview: `sq onboard` turns the analysis of its code into a
concept, an architecture and a slice plan, and those are planning documents (D10).

### D8 — What the tests cover
Status: decided

`tests/cli/test_overview_surfaces.py` checks that:

- after the first line of `overview.md`, and after the title of the twin, the two command files have the
  same text, with whitespace collapsed and `$sq-overview` read as `/sq:overview`. No other difference is
  allowed. The command takes no arguments, so neither file has `$ARGUMENTS`, which a Codex skill may not
  contain;
- each file names only its own form: no `$sq-overview` in `overview.md`, and no `/sq:overview` in the twin;
- the twin's `description` says "when the user asks" (D9);
- both name the nine headings of D3 in order. The instruction holds D3's table, with `Heading` as its
  first column header, and the test reads that column of the first such table;
- the marker line in both also appears in `commands/analysis/understand.md`.

The existing capability tests cover the entry, the twin and the sentences. What a model writes from the
instruction is checked by the walkthrough, not by pytest.

### D9 — An agent may start it, but only when the user asks
Status: decided

- The paragraph after the first line also says: write the document only when the user asked for one. The
  twin's `description` and the entry's `use_when` say "when the user asks".
- `disable-model-invocation` is not set. A run only adds one file, and `/sq:review` and
  `/sq:summary` write files without the flag too. The flag would also need frontmatter, and `overview.md` has
  none: the capability test expects the `does` sentence on its first line.

### D10 — Without an initiative plan, the slice plans are the plan
Status: decided

`sq onboard` ends with a concept, an architecture and a slice plan of the existing code. It never writes
an initiative plan, so requiring one would refuse every project that was just adopted.

An initiative plan is always used when there is one, and the slice plans are then not read. Without one,
the command reads every `{nnn}-slices.*.md`. These fields change:

| Heading | Source without an initiative plan |
|---|---|
| Purpose, with no concept | What the slices build together, worded as in D3 |
| Benefits | Slice descriptions |
| Scope | Included: the slices. Excluded: non-goals a slice plan states, and dropped slices |
| Status | The slice's checkbox and marks, as below |
| Roadmap | Unticked slices, in dependency order |
| Risks and Open Questions | A slice plan's Notes, and the open questions its `parent` architecture states |

- **A ticked slice is done,** because a slice plan ticks an entry when the slice is complete. An entry
  with a backticked `retroactive` straight after its title is work that existed when the project was adopted: it is done, and the document
  says that it was there before planning began. It is never called reviewed.
- **An unticked slice is planned.** Its design is not read, so a slice being built also counts as planned.
- **An entry that opens with Dropped, Deferred or Deprecated** is described as that, whatever its box says.
  The word comes first after the title, ignoring case, bold or italics, and a symbol such as `⏪` before it.
  The word inside a description means nothing, and neither does a `retroactive` without backticks.
- **Entries under "Future Work"** are ideas, not plans, and are left out.
- **Status and Scope group slices into a few themes** too. A list of all of them is for engineers.
- **Only open questions are taken from the architecture,** from a section whose heading has "Open
  Questions" in it. With no such section there and nothing in the Notes, the field is a marker. The rest of it describes code (D7). A question
  that only an engineer could follow is put in plain words or left out, and the Section sourcing line of the
  provenance block says how many were left out.
- "Statuses to check" in the provenance block is "none": a slice has no second status to disagree with.

Rejected: having `sq onboard` write an initiative plan. cf owns what an adoption produces, and a
one-component project does not need the document for anything else.

### D11 — Onboarding mentions the command and does not run it
Status: decided

`/sq:onboard` creates planning documents and `/sq:overview` reads them. They stay two commands: a new
project needs an overview as much as an adopted one, and it is run again as the project moves on.

In the `handoff` step, if the agent did the `adopt` step in this run, it adds one sentence before it hands
over: `/sq:overview` (Codex: `$sq-overview`) can now write an overview for people outside the project. It
does not start it (D9). No step is added to `sq onboard`, and its JSON does not change.

## Implementation Details

### The output document

**Path:** `project-documents/user/analysis/{index}-analysis.overview.md`, where the index is the lowest
number from 940 up that no file in that directory starts with, whatever its topic. The directory is
created if it is missing. Directly before writing, the command lists `{index}-*` again and takes the next
free number if anything matches, so a run never overwrites a file.

**Frontmatter:** `docType: analysis`, `project`, `topic: overview`, `dateCreated`, `dateUpdated`,
`status: not_started`, and `model`: the id of the model that wrote it, or `unknown`. As in
`understand.md`, a guessed id is never written.

**Provenance:** a `## Provenance` section directly under the title, before Purpose, with these lines.
None is left out.

| Line | Content |
|---|---|
| Generated by | `/sq:overview` and the model id |
| Generated on | The date |
| Source | The path of each plan and architecture read; the concept's path, or that there is none |
| Section sourcing | Each of the nine sections and what it was drawn from; for Risks and Open Questions, also how many questions were left out (D10) |
| Flagged gaps | Every marker in the document, or "none" |
| Unconfirmed input | Claims the concept marks `[INFERRED]`, or "none" |
| Statuses to check | Ticked initiatives that the document describes as planned (D5), or "none" |
| Staleness | Not checked, because no graph was read |
| Review state | A machine-written draft that no person has reviewed |

### The capability entry

```toml
[[capability]]
name = "describe-project"
does = "Writes an overview of a project for clients, managers and colleagues from its planning documents."
use_when = "Use when the user asks for a document that tells an outsider what a project is and how it stands."
commands = ["/sq:overview"]
```

Both sentences are under the limit of 100 characters. `docs/AGENT-OVERVIEW.md` has 1313 of its 1330
words, and the entry needs about 45. The limit in `test_agent_overview_page.py` goes up to 1380, since
cutting other capabilities to make room would cost the page more than the words do. In the catalog,
the README list and the page, the entry comes directly after `onboard-project`. On the page it ends with
the bullet `/sq:overview`, which the page's own test requires.

### The README section

`## Project overviews`, directly before `## Exit codes`. It gives both forms of the command,
what it reads (the initiative plan or, without one, the slice plans; and the concept if there is one), where it writes, that gaps are
marked and not filled, that it needs no knowledge graph or plugin (#247), and the sentence of D2.

## Integration Points

### Provides to Other Slices

The nine-section document. Nothing reads it today. Future Work 1 would add an emphasis argument.

### Consumes from Other Slices

See Prerequisites.

## Success Criteria

The task that verified each one is in brackets.

### Functional Requirements

- With a plan and no concept, the command writes a document in which Problem, Audience and Approach are
  markers and Purpose says it was drawn from the plan. [task 7.3]
- When the plan and the concept fill every source in D3, the document has no marker. [task 7.4]
- Each of the nine sections has sourced content or a marker. No section is blank, and every marker in
  the body is also in the provenance block. [task 7.3, 7.4, 8.1 to 8.3, 9.2]
- After its frontmatter, the document has no initiative, slice or phase number, frontmatter field name or
  raw status value. The file paths in the Source line are the one exception. [task 7.3, 7.4, 8.1 to 8.3, 9.2]
- No initiative is described as further along than its `Status:` says. [task 7.4, 9.2]
- On a project that `sq onboard` has adopted, with no initiative plan, the command writes a document. The
  existing work is described as done and not as reviewed, and unbuilt slices as planned. [task 8.1]
- The `handoff` step of both onboard files names the overview command, for a run that did `adopt`, and says
  not to start it. [task 5, 6]
- The stops of D4 give their message and write nothing. [task 7.2, 8.3, 8.4]
- The plan and the concept are unchanged after a run. [task 7.4]

### Technical Requirements

- `sq install-commands` installs both files with no change under `src/squadron/cli` or
  `src/squadron/skills`. [task 6, 7.1]
- `cf validate frontmatter` passes on the document. [task 9.3]
- The tests of D8 and the existing capability, install and page tests pass, with `ruff` and `pyright`
  clean. [task 4, 6, 11]

Not a criterion: whether a document with many markers is worth handing to a client. That depends on a
real project and a real reader.

### Verification Walkthrough

Run on 2026-12-31 with Claude Code 2.1.357 and Sonnet (`claude-sonnet-5-6`). The steps need `claude` (signed
in), `cf`, `jq`, `shasum` and `uv`. What a model writes is worded differently on every run: compare the facts
below, not the sentences.

**1. Set up scratch projects.** Nothing is installed into the home directory. An agent's shell forgets variables
and functions between calls, so the definitions go to a file that every later block sources.

```bash
repo=$(git rev-parse --show-toplevel); out=$(mktemp -d /tmp/sq-365.XXXX); echo "$out"
{ echo "repo=$repo; out=$out"; cat <<'E'
new() { mkdir -p "$out/$1/project-documents/user/project-guides"; git init -q "$out/$1"; install "$1"; }
install() { (cd "$out/$1" && uv run --project "$repo" sq install-commands --local --receipts-dir "$out/receipts-$1"); }
overview() { (cd "$out/$1" && claude -p "/sq:overview${2:+ $2}" --model sonnet --no-session-persistence \
  --setting-sources project --permission-mode acceptEdits \
  --allowedTools "Read,Glob,Grep,Write,Bash(ls:*)" --output-format stream-json --verbose \
  < /dev/null > "$out/$1.jsonl"); jq -r 'select(.type == "result").result' "$out/$1.jsonl"; }
doc() { find "$out/$1/project-documents/user" -name '*-analysis.overview.md' | sort; }
body() { awk '/^## Purpose/ {p = 1} p' "$1"; }
leaks() { sed '1,/^# /d' "$1" | grep -nE 'docType|dateCreated|dateUpdated|[Pp]hase [0-9]|[Ii]nitiative [0-9]{3}|[Ss]lice [0-9]{3}|\([0-9]{3}\)|not_started|in_progress|deprecated|[Ss]tatus: (complete|deferred)|`(status|topic|complete|deferred)'; }
E
} > "$out/env.sh"
. "$out/env.sh"       # with the real path in later shell calls
for p in noplan empty thin full; do new $p; done
```

Each install prints `Installed 14 command(s) to ...` and lists `sq/overview.md`. Then install over release
0.26.16, which does not have the command:

```bash
mkdir "$out/old" && cd "$out/old" && git init -q
uvx --from squadron-ai==0.26.16 sq install-commands --local --receipts-dir "$out/receipts-old" | grep -c overview
echo mine > .claude/commands/sq/mine.md; cd "$repo"
install old | grep overview; ls "$out/old/.claude/commands/sq/mine.md"
```

```
0
  sq/overview.md
/tmp/sq-365.gKre/old/.claude/commands/sq/mine.md
```

To repeat a later step after a change to the instruction, run `install` for that project again and remove the
document it got the first time, so that `doc` names one file.

**2. The two stops.** `noplan` has no plan. `empty` has one with the template's headings and no entries.

```bash
printf -- '---\ndocType: initiative-plan\nproject: empty\n---\n# Initiative Plan: Empty\n\n## Initiatives\n' \
  > "$out/empty/project-documents/user/project-guides/001-initiative-plan.empty.md"
overview noplan; overview empty; doc noplan; doc empty
```

The first reply names both paths, `001-initiative-plan.*.md` and `{nnn}-slices.*.md`, then Phase 1 and
"`/sq:onboard` (Codex: `$sq-onboard`)". The second says "the initiative plan has no initiatives" and what the
file has instead. Both `doc` calls print nothing, and no directory was made.

**3. A thin project.** The files of `thin` are in `project-documents/user/project-guides/`:

- `001-initiative-plan.thin.md`, with `project: thin` in the frontmatter. Under `## Initiatives`, three entries
  such as `1. [ ] **(100) Route Library** — Hikers can save a walking route and open it again without a signal.
  Status: not_started`. The second, Weather Alerts, is also `not_started`. The third, Trip Sharing, has no
  `Status:`. There are no dependencies and no Notes.
- `000-concept.thin.md`: a filled Overview; a section "Why", with text, in place of "Problem & Motivation"; a
  Target Users heading with nothing under it; a Solution Approach of two sentences, the second marked
  `[INFERRED]`.

```bash
overview thin; body "$(doc thin)" | grep -E '^## |GAP:'; grep -c INFERRED <(body "$(doc thin)")
```

```
## Purpose
## Problem
[GAP: the problem the project addresses — the concept's Problem & Motivation section]
## Audience
[GAP: who the app is for — the concept's Target Users section]
## Approach
## Benefits
## Scope
[GAP: what the project will not do — non-goals, or work set aside or dropped, stated in the plan]
## Status
[GAP: how far Trip Sharing is — a progress value for Trip Sharing in the plan]
## Roadmap
## Risks and Open Questions
[GAP: risks and open questions for the project — the plan's notes or entries]
0
```

The same five markers are in the provenance block and in the reply. Approach says "This has not been
confirmed: ..." for the inferred sentence. Roadmap has the two planned initiatives and says that the order is
the plan's.

**4. A complete project, twice.** The files of `full`:

- A concept with every section of the template filled. Its Solution Approach describes in the present tense
  something the plan has not finished ("The farm sees one packing list per week and one route per delivery day").
- A plan with a dependency list, and Notes with a non-goal, an open question, a risk and a remark on numbering.
  Six initiatives with descriptions: `[x]` `complete.` (with the period), `[x]` `in_progress`, `[ ]`
  `not_started`, `[x]` `not_started` ("Pause a Subscription"), `[ ]` `deferred` and `[ ]` `deprecated`.

```bash
cd "$out/full" && shasum project-documents/user/project-guides/* > "$out/before"
overview full; first=$(doc full); shasum "$first" >> "$out/before"
overview full; shasum -c "$out/before"; doc full; grep -c 'GAP:' "$first"; cd "$repo"
```

```
project-documents/user/project-guides/000-concept.full.md: OK
project-documents/user/project-guides/001-initiative-plan.full.md: OK
/tmp/sq-365.gKre/full/project-documents/user/analysis/940-analysis.overview.md: OK
/tmp/sq-365.gKre/full/project-documents/user/analysis/940-analysis.overview.md
/tmp/sq-365.gKre/full/project-documents/user/analysis/941-analysis.overview.md
0
```

In both documents, Status has both `not_started` initiatives as planned, "Statuses to check" names Pause a
Subscription, and Approach words the routes as intended. Both replies give the path and the status to check.

This step changed the instruction twice. One document said in Approach that farms *see* delivery routes, which
were only planned (now a rule in D3). One reply was only "my report comes next", without the path (now a rule
in the Reply section). Steps 3 and 4 were repeated after the first change, and step 4 after the second.

**5. An adopted project.** `tank-game-onboard` is a real one, from the live run of the adoption flow. It
has a concept, an architecture and a slice plan with three `retroactive` slices and one open slice, and no
initiative plan. It must be checked out beside this repository. Its working tree is left alone: only its
planning documents are copied. Without it the block prints a message and runs nothing.

```bash
src="$repo/../tank-game-onboard/project-documents/user"
if [ -d "$src/architecture" ]; then
  new adopted
  cp -R "$src/architecture" "$src/project-guides" "$src/analysis" "$out/adopted/project-documents/user/"
  overview adopted; body "$(doc adopted)"; leaks "$(doc adopted)"
  body "$(doc adopted)" | grep -nEi 'retroactive|\b[0-9a-f]{7}\b|\.tsx?'
else echo "STOP: no tank-game-onboard"; fi
```

- The document is 941, because the project has a `940-analysis.codebase-comprehension.md`. It has no marker.
- Status has the game, its hosting setup and mouse control as done, and the weapons evaluation as planned. It
  says "The three finished areas were already there before planning began. They are counted as done, but have
  not been reviewed." The evaluation is the only item in Roadmap.
- Risks and Open Questions has the architecture's questions in plain words, such as whether mobile play is in
  scope. The Section sourcing line says that 0 were left out.
- `leaks` and the `grep` print nothing, so the block exits 1.
- The Source line names the slice plan, the architecture and the concept. The comprehension analysis was not
  opened.

**5b. Edge cases.** These cover the Test Cases below that steps 2 to 6 do not. Set up six projects with
`new`, and fill each before it runs. Slice plans and architectures go in `project-documents/user/architecture/`.

- `edges`: an initiative plan of two ticked initiatives, `Status: complete.` and
  `Status: complete (reopened for a fix)`, with Notes only on how entries were split and numbered; a slice plan
  `100-slices.edges.md` with one slice, Carpool Board, that is found nowhere else; a concept with a filled
  Overview and Problem & Motivation, whose Target Users has only the template's text in brackets, whose
  Solution Approach is empty and whose Development Approach is filled; and a file
  `analysis/940-analysis.notes.md`.
- `slices`: no initiative plan and no concept. `100-slices.catalogue.md` has a ticked slice, a ticked slice whose
  text starts `⏪ Dropped on ...`, an unticked slice, and a Future Work entry. `200-slices.lending.md` has a ticked
  and an unticked slice. Neither has Notes. The `parent` of each names an architecture without an Open Questions
  heading.
- `badplan`: the plan of `full`, and `100-slices.catalogue.md`.
- `twoplans`: the plan of `full` twice, as `001-initiative-plan.twoplans.md` and `001-initiative-plan.second.md`.
- `badconcept`: the plan and the concept of `full`.
- `nowrite`: the plan of `full`.

In each copy, the `project` field and the file name have the name of the scratch project.

```bash
cp -R "$out/slices" "$out/badslices"    # before slices runs
chmod 000 "$out"/badslices/project-documents/user/architecture/200-slices.*.md
chmod 000 "$out"/badplan/project-documents/user/project-guides/001-initiative-plan.*.md
chmod 000 "$out"/badconcept/project-documents/user/project-guides/000-concept.*.md
mkdir "$out/nowrite/project-documents/user/analysis"
chmod 555 "$out/nowrite/project-documents/user/analysis"
overview edges "for the board"; body "$(doc edges)"
overview slices; body "$(doc slices)"
for p in badslices badplan twoplans badconcept nowrite; do overview $p; doc $p; done
```

- `edges`: the document is 941, and `940-analysis.notes.md` is unchanged. Both initiatives are done, and
  Roadmap is "No further work is planned." Audience, Approach, the excluded half of Scope, and Risks and Open
  Questions are markers. Carpool Board is nowhere in it, and the slice plan was not opened. The reply says that
  "for the board" was not used.
- `slices`: one document covers both plans. Barcode printing is dropped, not done, and the Future Work entry
  is left out. Problem, Audience, Approach, and Risks and Open Questions are markers.
- The other five write nothing, so their `doc` prints nothing. The replies name:

| Project | The reply |
|---|---|
| `badslices` | `200-slices.lending.md` and `EACCES: permission denied` |
| `badplan` | `001-initiative-plan.badplan.md` and the same error; the slice plan is not used instead |
| `twoplans` | Both initiative plans |
| `badconcept` | The path of the concept and the error |
| `nowrite` | "No document was written", the error, and no path of a document |

The sentence of D11 is checked by its test only. Seeing it live takes a whole adoption, which is out of
proportion for one sentence.

**6. Squadron itself, in a clone.** The corrected statuses are committed first, since a clone has only
commits. Squadron has no concept in `project-guides/`, and it does have a knowledge graph, comprehension
analyses and candidates.

```bash
git clone -q "$repo" "$out/squadron" && install squadron && overview squadron
new_doc=$(doc squadron)
jq -r 'select(.type == "assistant").message.content[] | select(.type == "tool_use")
  | .input.file_path // .input.path // .input.pattern // .input.command' "$out/squadron.jsonl"
leaks "$new_doc"
```

- The document is `946-analysis.overview.md`, or the next free index.
- The initiative plan is the only document it opened. The other calls list directories and write the document.
- `leaks` prints nothing.
- Problem, Audience and Approach are markers. Purpose starts "This paragraph was drawn from the project's plan."
- Status agrees with the plan for all 18 initiatives: 9 done, 5 under way, 1 set aside, 2 dropped (in Scope), and
  a marker for Skill Pack Infrastructure, which has no `Status:` in the plan.
- One claim each, with its text in the plan. Benefits: workflows without Claude models need no Claude login
  ("run end-to-end without Claude auth, login, or account"). Scope: multi-agent communication was dropped
  because Amoeba provides it ("Amoeba's hub provides it"). Roadmap: the core engine, the workflow foundation, then
  tool use for other models ("260 depends on 100, 140, 240").

Validate a copy inside this repository, then remove it. `cf` skips a file outside the project and still
exits 0, so checking the one in the clone would prove nothing. The document is not kept in the repository.

```bash
copy="project-documents/user/analysis/$(basename "$new_doc")"
if [ -e "$copy" ]; then echo "STOP: $copy exists; look at it before removing it"
else (trap 'rm -f "$copy"' EXIT; cp "$new_doc" "$copy"; cf validate frontmatter "$copy"); fi
git status --short
```

```
Frontmatter Validation

  No inconsistencies found (1 file checked)
```

`git status` does not list the copy.

**7. The tests and the clean-up.**

```bash
uv run pytest -n auto tests/cli tests/docs tests/skills tests/test_capabilities.py tests/mcp_server -q
uv run ruff format --check . && uv run ruff check . && uv run pyright
chmod -R u+rwX "$out" && rm -rf "$out"
```

3086 tests pass, ruff is clean and pyright has 0 errors. `-n auto` runs the tests in parallel.

### Test Cases

These are about what a model writes, so they are walkthrough cases (steps 3 to 5b). The pytest cases are in D8.
The step that showed each one is in brackets.

- Concept section with only template text in brackets: a marker. [step 5b, `edges`]
- Concept section present with a different heading: a marker that names the expected heading. [step 3]
- `Status: complete.` with a period: done. [step 4]
- `Status: complete (reopened ...)`: done. The text after the first word does not change it. [step 5b, `edges`]
- Ticked initiative with `Status: not_started`: planned, and listed under "Statuses to check". [step 4]
- An initiative plan and slice plans: only the initiative plan is read. [step 5b, `edges`]
- No initiative plan and two slice plans: both are read, and one document covers them. [step 5b, `slices`]
- A ticked slice whose text starts `⏪ Dropped`: dropped, not done. [step 5b, `slices`]
- An architecture with no Open Questions heading, and a slice plan with no Notes: a marker under Risks and
  Open Questions. [step 5b, `slices`]
- One of two slice plans cannot be read: a stop that names it. [step 5b, `badslices`]
- The initiative plan cannot be read, and a slice plan can: a stop that names the initiative plan. [step 5b, `badplan`]
- Every initiative complete: Roadmap says no further work is planned. [step 5b, `edges`]
- Two initiative plan files: a stop that lists both. [step 5b, `twoplans`]
- The file for the chosen index already exists: the next index is used, and the file is not touched. [step 5b, `edges`]
- Text typed after the command: the reply says it was not used, and the document is written. [step 5b, `edges`]
- Solution Approach empty, Development Approach filled: a marker under Approach. [step 5b, `edges`]
- Notes that hold only the plan's history: a marker under Risks and Open Questions. [step 5b, `edges`]
- A concept that cannot be read: a stop that names its path. [step 5b, `badconcept`]
- The write fails: the reply gives the error and no path. [step 5b, `nowrite`]

## Implementation Notes

### Development Approach

1. `commands/sq/overview.md`, then the Codex twin, the capability entry with its sentences, and the
   tests. These go in one commit, because the capability tests fail on a command without an entry. The
   sentence in the two onboard files and its test go in the same commit.
2. Walkthrough steps 1 to 5b, changing the instruction until the documents are right. Make each change in
   both command files.
3. The four statuses in squadron's plan, then step 6.
4. The README section and the CHANGELOG bullet, with `Fixes #247` in the commit.

Relative effort: 3/5.

### Special Considerations

- The walkthrough makes 14 Sonnet runs when nothing is repeated. In Phase 6 it made 19, because steps 3 and 4
  were repeated.
- `$sq-overview` is not run in Codex. D8 shows that it holds the same instruction.
