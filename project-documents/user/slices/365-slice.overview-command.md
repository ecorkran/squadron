---
docType: slice-design
slice: overview-command
project: squadron
parent: user/architecture/360-slices.document-intelligence.md
dependencies: []
interfaces: []
dateCreated: 20260824
dateUpdated: 20261231
status: not_started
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

`/sq:overview` (Codex: `$sq-overview`) reads a project's initiative plan, and its concept if there is
one, and writes an overview for a reader who does not build the project: what it is, who it is for,
what is done and what comes next. It is Capability 2 of `360-arch.document-intelligence.md`.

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

None in this initiative. `sq install-commands`, the twin rule (slice 925) and the capability catalog
(slice 480) have shipped.

### Interfaces Required

| Input, under `project-documents/user/project-guides/` | Required | Format owned by |
|---|---|---|
| `001-initiative-plan.{project}.md` | Yes | `guide.ai-project.001-initiative-plan` |
| `000-concept.{project}.md` | No | `guide.ai-project.000-concept` |

## Architecture

### Component Structure

| File | Change |
|---|---|
| `commands/sq/overview.md` | New: the whole instruction |
| `commands/agents/sq-overview/SKILL.md` | New: the same instruction, with Codex frontmatter (D2) |
| `src/squadron/data/capabilities.toml` | One entry |
| `README.md` | The entry's `does` sentence; a section on the command |
| `docs/AGENT-OVERVIEW.md` | Both sentences of the entry, and a bullet that names `/sq:overview` |
| `tests/cli/test_overview_surfaces.py` | New: D8 |
| `tests/cli/test_install_commands.py` | `overview.md` in the expected files |
| `tests/test_capabilities.py` | `describe-project` in the expected names |
| `tests/docs/test_agent_overview_page.py` | The word limit |

### Data Flow

```
/sq:overview
  1. find the plan ──── none, unreadable, or several ──> stop, nothing written
  2. read its initiatives ──── none ──> stop, nothing written
  3. read the concept, if there is one ──── unreadable ──> stop, nothing written
  4. for each of the nine fields: take it from its source, or write a marker
  5. apply the translation rules
  6. write user/analysis/{index}-analysis.overview.md and reply with its path and its markers
```

There is no confirmation step. A run only adds a new file, so an unwanted one costs a deletion.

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

The document has these nine `##` sections, with these headings, in this order:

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
  Motivation; Users or Audience; Solution. "Approach" alone is not a key word, because the concept
  template also has a "Development Approach". When nothing matches, the marker names the heading that was
  expected.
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

- **No usable plan file.** With none, or one that cannot be read, the message names the expected path
  and says that Phase 1 of the process guide produces it. With several, it lists them.
- **No initiatives in the plan.** Most fields come from them. The message says what was expected and
  what the file has instead.
- **A concept that cannot be read.** The message names its path. Markers would tell the reader that the
  concept says nothing.

The project's name is the plan's `project:` field, or the name in the file name if the field is
absent. The concept is `000-concept.{project}.md`. A concept under another name is not read, and the
reply says so.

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

A ticked initiative that says `not_started` is described as planned. The provenance block and the
reply list it, because its status may be out of date. The command never changes the plan.

### D6 — Plain words, the project's own terms
Status: decided

- **Process vocabulary goes:** initiative and slice numbers, phase numbers, frontmatter field names
  and raw status values. An initiative appears by its title without the number, or in plainer words
  when the title would mean nothing to an outsider. The provenance block then names the title.
- **The product's vocabulary stays.** An overview of squadron may say "pipeline" and "review".
- **Uncertainty survives.** A concept written by `/sq:analysis understand concept` marks some
  sentences `[INFERRED]`. The overview words such a claim as unconfirmed, drops the marker, and lists
  the claim in the provenance block. The document itself contains no `[INFERRED]`.

### D7 — Only planning documents are read
Status: decided

The command does not read the knowledge graph, comprehension analyses or initiative candidates, even
when they exist. The first two describe code, not intent. Candidates are suggestions nobody has
adopted, and would appear as the project's roadmap. The instruction gives these reasons.

An inherited project still gets a good overview: once its owner adopts a concept and an initiative
plan, those are the normal inputs.

### D8 — What the tests cover
Status: decided

`tests/cli/test_overview_surfaces.py` checks that:

- from the first `##` heading on, the two command files have the same text, with whitespace collapsed
  and `$sq-overview` read as `/sq:overview`. No other difference is allowed;
- both name the nine headings of D3 in order;
- the marker line in both also appears in `commands/analysis/understand.md`.

The existing capability tests cover the entry, the twin and the sentences. What a model writes from the
instruction is checked by the walkthrough, not by pytest.

### D9 — An agent may start it, but only when the user asks
Status: decided

- The paragraph after the first line also says: write the document only when the user asked for one. The
  twin's `description` and the entry's `use_when` say "when the user asks".
- `disable-model-invocation` is not set. A run only adds one file, and `/sq:review` and
  `/sq:summary` write files without the flag too. The flag also needs frontmatter at the top of `overview.md`, where
  the capability test expects the `does` sentence.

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
| Source | The plan's path; the concept's path, or that there is none |
| Section sourcing | Each of the nine sections and what it was drawn from |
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
what it reads (the initiative plan, and the concept if there is one), where it writes, that gaps are
marked and not filled, that it needs no knowledge graph or plugin (#247), and the sentence of D2.

## Integration Points

### Provides to Other Slices

The nine-section document. Nothing reads it today. Future Work 1 would add an emphasis argument.

### Consumes from Other Slices

- 480: `capabilities.toml` and the tests that compare the texts with it.
- 361: the marker and the shape of the provenance block, repeated here (D1).

## Success Criteria

### Functional Requirements

- With a plan and no concept, the command writes a document in which Problem, Audience and Approach are
  markers and Purpose says it was drawn from the plan.
- When the plan and the concept fill every source in D3, the document has no marker.
- Each of the nine sections has sourced content or a marker. No section is blank, and every marker in
  the body is also in the provenance block.
- After its frontmatter, the document has no initiative, slice or phase number, frontmatter field name or
  raw status value. The file paths in the Source line are the one exception.
- No initiative is described as further along than its `Status:` says.
- The stops of D4 give their message and write nothing.
- The plan and the concept are unchanged after a run.

### Technical Requirements

- `sq install-commands` installs both files with no change under `src/squadron/cli` or
  `src/squadron/skills`.
- `cf validate frontmatter` passes on the document.
- The tests of D8 and the existing capability, install and page tests pass, with `ruff` and `pyright`
  clean.

Not a criterion: whether a document with many markers is worth handing to a client. That depends on a
real project and a real reader.

### Verification Walkthrough

Draft, to be replaced by the steps as run in Phase 6. `/sq:overview` does not exist before then.

**1. Set up scratch projects.** Nothing is installed into the home directory.

```bash
repo=$(git rev-parse --show-toplevel); out=$(mktemp -d /tmp/sq-365.XXXX)
new() { mkdir -p "$out/$1/project-documents/user/project-guides"; git init -q "$out/$1"; install "$1"; }
install() { (cd "$out/$1" && uv run --project "$repo" sq install-commands --local --receipts-dir "$out/receipts-$1"); }
overview() { (cd "$out/$1" && claude -p "/sq:overview" --model sonnet --no-session-persistence \
  --setting-sources project --permission-mode acceptEdits \
  --allowedTools "Read,Glob,Grep,Write,Bash(ls:*)" --output-format stream-json --verbose \
  < /dev/null > "$out/$1.jsonl"); jq -r 'select(.type == "result").result' "$out/$1.jsonl"; }
doc() { ls "$out/$1"/project-documents/user/analysis/*-analysis.overview.md; }
body() { awk '/^## Purpose/ {p = 1} p' "$1"; }
for p in noplan empty thin full; do new $p; done
```

Each install lists `sq/overview.md` among its files. Then install over the last release without the
command:

```bash
mkdir "$out/old" && cd "$out/old" && git init -q
uvx --from squadron-ai==0.26.16 sq install-commands --local --receipts-dir "$out/receipts-old" | grep -c overview
echo mine > .claude/commands/sq/mine.md; cd "$repo"
install old | grep overview; ls "$out/old/.claude/commands/sq/mine.md"
```

It prints 0, then `sq/overview.md`, then the path of the user's own file, which is still there.

**2. The two stops.** `noplan` has no plan. `empty` has one with the template's headings and no entries.

```bash
printf -- '---\ndocType: initiative-plan\nproject: empty\n---\n# Initiative Plan: Empty\n\n## Initiatives\n' \
  > "$out/empty/project-documents/user/project-guides/001-initiative-plan.empty.md"
overview noplan; overview empty; doc noplan; doc empty
```

The first reply names `001-initiative-plan.{project}.md` and Phase 1. The second says the plan has no
initiatives. Both `doc` calls fail with "No such file or directory" (zsh: "no matches found").

**3. A thin project.** Write a plan of three entries with a title and a one-line description each, and no
dependencies or Notes. Two say `not_started` and one has no status. Write a concept with a filled
Overview, "Why" in place of "Problem & Motivation", an empty Target Users, and a Solution Approach with
one `[INFERRED]` sentence.

```bash
overview thin; body "$(doc thin)" | grep -E '^## |GAP:'; grep -c INFERRED <(body "$(doc thin)")
```

The nine headings of D3 appear in order. There are markers under Problem (naming "Problem &
Motivation"), Audience, Scope, Status (for one initiative), and Risks and Open Questions, and none under
Purpose or Approach. The count is 0, and Approach words the inferred claim as unconfirmed. Roadmap has the
two planned initiatives and says it follows the plan's order.

**4. A complete project, twice.** Write a concept with every section filled, and a plan with
dependencies, a non-goal, an open question, and six initiatives: one for each of the five status words of
D5, and a ticked one that says `not_started`.

```bash
cd "$out/full" && shasum project-documents/user/project-guides/* > "$out/before"
overview full; first=$(doc full); shasum "$first" >> "$out/before"
overview full; shasum -c "$out/before"; doc full; grep -c 'GAP:' "$first"; cd "$repo"
```

Every checksum is `OK`. There are two documents, 940 and 941. The count is 0. Status describes both
`not_started` initiatives as planned, and "Statuses to check" names the ticked one.

**5. Squadron itself, in a clone.** Commit the corrected statuses first, since a clone has only
commits. Squadron has no concept, and it does have a knowledge graph, comprehension analyses and
candidates.

```bash
git clone -q "$repo" "$out/squadron" && install squadron && overview squadron
new_doc=$(doc squadron)
jq -r 'select(.type == "assistant").message.content[] | select(.type == "tool_use")
  | .input.file_path // .input.path // .input.pattern // .input.command' "$out/squadron.jsonl"
sed '1,/^# /d' "$new_doc" | grep -nE 'docType|[Pp]hase [0-9]|[Ii]nitiative [0-9]{3}|[Ss]lice [0-9]{3}|\([0-9]{3}\)|not_started|in_progress'
```

- The document is `946-analysis.overview.md`, or the next free index.
- The list of files read has the initiative plan and nothing from `.understand-anything/`, and no
  comprehension or candidates document.
- The `grep` prints nothing.
- Problem, Audience and Approach are markers. Purpose says it was drawn from the plan.
- Compare Status with the plan's `Status:` values, one initiative at a time. Skill Pack Infrastructure
  has no `Status:` in the plan, so it gets a marker. Then find the text in the plan behind
  one claim each from Benefits, Scope and Roadmap. A claim with no text behind it is a failure.

Validate a copy inside this repository, then remove it. `cf` skips a file outside the project and still
exits 0, so checking the one in the clone would prove nothing. The document is not kept in the repository.

```bash
copy="project-documents/user/analysis/$(basename "$new_doc")"
[ ! -e "$copy" ] && cp "$new_doc" "$copy" && { cf validate frontmatter "$copy"; rm "$copy"; }
```

The output says "1 file checked" with no inconsistencies, and `git status` does not list the copy.

**6. The tests and the clean-up.**

```bash
uv run pytest tests/cli tests/docs tests/skills tests/test_capabilities.py tests/mcp_server -q
uv run ruff format --check . && uv run ruff check . && uv run pyright
rm -rf "$out"
```

All pass, with zero pyright errors.

### Test Cases

These are about what a model writes, so they are walkthrough cases. The pytest cases are in D8.

- Concept section with only template text in brackets: a marker.
- Concept section present with a different heading: a marker that names the expected heading.
- `Status: complete.` with a period: done.
- `Status: complete (reopened ...)`: done. The text after the first word does not change it.
- Ticked initiative with `Status: not_started`: planned, and listed under "Statuses to check".
- Every initiative complete: Roadmap says no further work is planned.
- Two initiative plan files: a stop that lists both.
- The file for the chosen index already exists: the next index is used, and the file is not touched.
- Text typed after the command: the reply says it was not used, and the document is written.
- Solution Approach empty, Development Approach filled: a marker under Approach.
- Notes that hold only the plan's history: a marker under Risks and Open Questions.
- A concept that cannot be read: a stop that names its path.
- The write fails: the reply gives the error and no path.

## Implementation Notes

### Development Approach

1. `commands/sq/overview.md`, then the Codex twin, the capability entry with its sentences, and the
   tests. These go in one commit, because the capability tests fail on a command without an entry.
2. Walkthrough steps 1 to 4, changing the instruction until the documents are right. Make each change in
   both command files.
3. The four statuses in squadron's plan, then step 5.
4. The README section and the CHANGELOG bullet, with `Fixes #247` in the commit.

Relative effort: 3/5.

### Special Considerations

- The steps that call a model cost about six Sonnet runs. That is within the authorized spend.
- `$sq-overview` is not run in Codex. D8 shows that it holds the same instruction.
