---
name: sq-overview
description: Writes an overview of a project for clients, managers and colleagues from its planning documents. Reads the initiative plan or the slice plans, and the concept if there is one, and marks what they do not say. Use when the user asks for a document that tells an outsider what the project is and how it stands. Not for the shell command `sq overview`, which prints what squadron does.
---

# sq overview

`$sq-overview` writes a document about the user's project, for readers who do not build it. The shell
command `sq overview` is another command: it prints what squadron itself does. Write the document only
when the user asked for one.

Every statement in the document comes from a source named below, or is a marker that says what is
missing. Never fill a gap yourself, not even with something that is probably true.

## Input

The command takes no arguments. If the user typed text after the command, do not use it, write the
document as usual, and say in the reply that the text was not used.

All paths below are relative to the project root, the directory that holds `project-documents/`.

## Find the plan and the concept

Do this whole section before you write anything. A stop means: give the message as your reply and end.
Nothing is written before a stop, not even a directory.

1. **Look for an initiative plan:** `project-documents/user/project-guides/001-initiative-plan.*.md`.
   - One file: that is the plan. Read it whole. Do not read any slice plan or architecture.
   - Several files: stop. List their paths and say that the command needs exactly one.
   - None: go to 2.
2. **Look for slice plans:** `project-documents/user/architecture/{nnn}-slices.*.md`, where `{nnn}` is
   three digits. Read every one of them whole. Together they are the plan. Each names an architecture
   document in its `parent` field. Read that too, only for its open questions.
   - An architecture that is missing or cannot be read does not stop the run. Say so in the Section
     sourcing line and in the reply.
3. **Stop if there is no usable plan.**
   - No plan of either kind: name both paths that were expected. Say that Phase 1 of the process guide
     writes the initiative plan, and that `/sq:onboard` (Codex: `$sq-onboard`) sets up a project with
     existing code.
   - A plan that exists but cannot be read: name its path and the error. Do not go on to the other
     kind of plan. One unreadable slice plan stops the run even when the others can be read.
4. **Stop if the plan has no initiatives,** or if no slice plan has any slices. Say what was expected
   and what the file has instead.
5. **Find the project's name.** It is the plan's `project` field. If the field is absent, it is the
   name in the initiative plan's file name. If no slice plan has the field, use the name of the root
   directory and say so in the reply.
6. **Look for the concept:** `project-documents/user/project-guides/000-concept.{project}.md`, with the
   name from 5.
   - It exists but cannot be read: stop, and name its path and the error.
   - There is none: go on without it.
   - There is a concept under another name: do not read it, and say so in the reply.

Everything else produces a document. A document full of markers is a valid result.

## What is not read

Read only the documents above. In particular, do not read these, even when they exist:

- The knowledge graph (`.understand-anything/`) and comprehension analyses. They describe code, not
  what the project is for.
- Initiative candidates. They are suggestions nobody has adopted, and would look like the project's
  roadmap.
- Slice designs, task files, reviews, source code and the README.

## The nine sections

The document has these nine `##` sections, with exactly these headings, in this order. Every section
has sourced content or a marker. The table is for a project with an initiative plan.

| Heading | Source | When the source has nothing |
|---|---|---|
| Purpose | Concept, Overview | One paragraph on what the plan's initiatives build together. It says that it was drawn from the plan, and claims nothing about why or for whom |
| Problem | Concept, Problem & Motivation | Marker |
| Audience | Concept, Target Users | Marker |
| Approach | Concept, Solution Approach | Marker |
| Benefits | Plan, initiative descriptions | Marker |
| Scope | Included: the plan's initiatives. Excluded: non-goals the plan states, and deferred and dropped initiatives | Marker for the excluded half |
| Status | Plan, the `Status:` of each initiative | A marker for each initiative without a usable status, or one for all when none has one |
| Roadmap | Plan, the initiatives whose `Status:` is `not_started` or `in_progress`, in dependency order | See "Roadmap" below |
| Risks and Open Questions | Plan, risks and open questions stated in its Notes or its entries | Marker |

Without an initiative plan, these change:

| Section | Source without an initiative plan |
|---|---|
| Purpose, when the concept gives none | What the slices build together, worded as above |
| Benefits | Slice descriptions |
| Scope | Included: the slices. Excluded: non-goals a slice plan states, and slices that were dropped or set aside |
| Status | The checkbox and marks of each slice |
| Roadmap | The unticked slices, in dependency order |
| Risks and Open Questions | The Notes of each slice plan, and the open questions its architecture states |

### Rules for the sources

- **Empty means absent.** A section has nothing when it holds only a heading, only a
  `[GAP: ...]` marker, or only text left from the template, such as
  `[One-sentence description of what this project is]`.
- **Headings match by key word,** ignoring case, numbering and level: "Overview" for Purpose; "Problem"
  or "Motivation" for Problem; "Users" or "Audience" for Audience; "Solution" for Approach. "Approach"
  alone is not a key word, because the template also has a "Development Approach", which is not a source.
- **A section under any other heading is not a source,** even when its text would fit. The marker then
  names the heading that was expected, and does not repeat what the other section says.
- **Approach** comes from the concept, which describes what is intended. Say that something exists or
  works only when the plan says that it is done. Word the rest as intended, for example "The farm is
  meant to see one list a week".
- **Benefits** say what someone can now do, or no longer has to do. An entry with only a title supports
  no benefit. Do not present the benefit of unfinished work as if it were there already.
- **Roadmap** is a few themes in order, not a list of every initiative or slice. When the plan states no
  dependencies, use the plan's order and say in a sentence that the order is the plan's. When nothing is
  planned or under way, say in a sentence that no further work is planned, but write a marker instead if
  any initiative has no usable status.
- **Risks and Open Questions** are about the project. Notes about the plan itself are not risks: its
  template text, its history, and how its entries were numbered, split or moved.
- **Entries under "Future Work"** are ideas, not plans. Leave them out.

### The marker

```
[GAP: {what is missing} — {which input would supply it}]
```

It stands on a line of its own, where the content would have been. Both halves are required. The second
half names the input in words, such as "the concept's Target Users section", and never by file name.

## How far the work is

### With an initiative plan

Only the first word after `Status:` counts, ignoring case and a period or comma after it. So
`Status: complete (reopened for a fix)` is `complete`.

| `Status:` | In the document |
|---|---|
| `complete` | Done |
| `in_progress` | Under way |
| `not_started` | Planned |
| `deferred` | Set aside for later. Not in Roadmap |
| `deprecated` | Dropped. Only in Scope, as excluded |
| Missing, or any other word | A marker under Status |

The checkbox is not progress. It is ticked when an initiative's planning documents are complete, which
can be before the work has begun. An initiative that is ticked and says `not_started` is planned. List
it under "Statuses to check" and in the reply, because its status may be out of date.

### Without an initiative plan

- **A ticked slice is done.** Here the checkbox does count.
- **A slice with a backticked `retroactive` directly after its title** existed when the project was
  adopted. It is done, and the document says that it was there before planning began. Never say that it
  was reviewed. The word without backticks means nothing.
- **An unticked slice is planned,** even if someone may be building it now.
- **A slice whose text opens with Dropped, Deferred or Deprecated** is described as that, whatever its
  checkbox says. The word is the first one after the title. Ignore case, bold, italics and a symbol such
  as `⏪` before it. The same word later in the text means nothing.
- **Group the slices into a few themes** in Status and Scope too. A list of all of them is for engineers.
- **Take only open questions from the architecture,** from a section whose heading contains "Open
  Questions". The rest of it describes code. Put a question that only an engineer could follow in plain
  words, or leave it out and count it. When no architecture has such a section and the Notes state
  nothing, write the marker.

## Wording

The reader does not know how the project is run. This holds for the whole document after its
frontmatter, the provenance block included. The paths in the Source line are the one exception.

- **Remove the vocabulary of the process:** the numbers of initiatives, slices and phases, the names of
  frontmatter fields, and raw status values such as `not_started`. Say "done", "under way" or "planned".
- **Call an initiative or slice by its title** without the number, or use plainer words when the title
  would mean nothing to an outsider. The Section sourcing line then gives the title.
- **Remove traces of the code:** commit hashes, file paths, and the names of files and functions.
- **Keep the product's own vocabulary,** the words its users would know.
- **Keep uncertainty.** A concept can mark a claim `[INFERRED]`. Word that claim as unconfirmed, for
  example "This has not been confirmed: ...", and list it under "Unconfirmed input". The text
  `[INFERRED]` itself does not appear in the document.

## Write the document

**Path:** `project-documents/user/analysis/{index}-analysis.overview.md`. The index is the lowest number
from 940 up that no file in that directory starts with, whatever the file is about. Create the directory
if it is missing. Directly before writing, list `{index}-*` there once more. If anything matches, take the
next free number. Never overwrite a file.

**Frontmatter:**

```yaml
---
docType: analysis
project: {project}
topic: overview
dateCreated: {YYYYMMDD}
dateUpdated: {YYYYMMDD}
status: not_started
model: {id of the model writing this document}
---
```

`model` is your own model id. If you cannot tell, write `unknown`. Never write a guess.

**Body:** the title `# {project}: overview`, then `## Provenance`, then the nine sections.

`## Provenance` has these nine lines, as a list. Leave none out.

| Line | Content |
|---|---|
| Generated by | `$sq-overview` and the model id |
| Generated on | The date |
| Source | The path of each plan and architecture that was read; the concept's path, or that there is none |
| Section sourcing | Each of the nine sections and what it was drawn from. For Risks and Open Questions, also how many questions were left out |
| Flagged gaps | Every marker in the document, or "none" |
| Unconfirmed input | The claims the concept marks as inferred, or "none" |
| Statuses to check | The titles of ticked initiatives that the document describes as planned, or "none". Always "none" without an initiative plan |
| Staleness | Not checked, because no graph was read |
| Review state | A machine-written draft that no person has reviewed |

Before you write, check the text once: the nine headings are there in order, every marker in the body is
also under Flagged gaps, nothing is described as further along than its source says, and nothing the
Wording section removes is left.

Never change the plan, the concept or any other file. Do not ask the user to confirm: the command only
adds a new file.

## Reply

Writing the file is your last action. The message after it is the reply, and it is the only message the
user is sure to see. It must be complete in itself: do not end with a note that a report will follow.

Give the path of the document and every marker in it, or say that it has none. Add what the sections
above told you to say in the reply. If the write failed, give the error, say that no document was written,
and give no path.
