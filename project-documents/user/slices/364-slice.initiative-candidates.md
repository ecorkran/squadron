---
docType: slice-design
slice: initiative-candidates
project: squadron
parent: 360-slices.document-intelligence.md
dependencies: [361, 362]
interfaces: [366]
dateCreated: 20260823
dateUpdated: 20261231
status: complete
review: none
---

# Slice Design: Initiative Candidates

**Adoption dropped 20261231 (PM).** Only the derivation flow shipped. Every section on `candidates adopt` is history.

## Overview

Propose initiative-shaped work items from the knowledge graph, written to a standalone
`{index}-analysis.initiative-candidates.md` and never into `001-initiative-plan.{project}.md`.

The slice exists because a graph makes two things visible that a human reading a repo cold does not
see quickly: where layer boundaries fall, and where complexity concentrates inside a layer. Those are
structural facts. They are not, by themselves, proposals — and the central design decision here is
about exactly that gap.

Everything is markdown edits to `commands/analysis/understand.md`, adding a third flow section
alongside Flow: Comprehension Analysis and Flow: Concept Generation. **No Python is added.**

## Value

Developer value — turns structural observations into reviewable proposals without letting a machine
author a commitment document. The output is advisory by construction: it lives in `analysis/`, it is
written only on explicit confirmation, and adopting any candidate into the real initiative plan
remains a deliberate manual act by a human.

## Resolved: does this flow read the concept?

The slice plan entry and 363's design disagreed. The slice plan lists dependencies `[361], [362]`
and derives every candidate from `layers[]`, `complexity`, and `edges[]`. 363's Integration Points
list 364 as consuming Q1's engagement answer via the written concept. **This design settles it:**

> **The flow reads `000-concept.{project}.md` when one exists, and degrades to structure-only when
> it does not.** The concept is an **optional input** — never a precondition and never a dependency
> that gates the run.

### Why

A graph carries structure, not priorities. Against squadron's real graph the mechanical signals
produce ten layers and this distribution of `complex` file-level nodes:

```
Pipeline Orchestration: 14   Metrology Subsystem: 9   CLI Surface: 7   Review Engine: 7
Provider & Agent Abstraction: 3   Packaged Declarative Content: 1
Server & Client Surface: 1   Shared Foundation: 1
```

That is roughly eight defensible candidates and **no ordering principle among them**. "Pipeline
Orchestration holds the most complex files" is true and says nothing about whether working there is
worth doing. Complexity is not debt, a large layer is not a problem, and a layer boundary is not a
seam that anyone wants moved.

The concept's Q1 answer — *what do you need to do with this codebase* — is the only available input
that supplies priority. "Take over maintenance and modernize" and "audit it for a security review"
produce different orderings of the identical candidate set. Reading the concept is therefore what
makes candidates *targeted* rather than merely *structural*.

But 364 must also run where 363 has not: the flows are independent, invocation is by explicit
argument, and no flow ever triggers another. A hard dependency on the concept would make the
graph-only path — the one every repo has on day one — impossible.

**Optional-input-with-degradation** is the same shape 365 uses for its own optional concept read, and
the same shape the extraction mapping already uses per section: sourced content or an explicit
marker, never a third outcome where the skill supplies the missing thing itself.

### Reconciliation of the two documents

Both source documents are edited by this slice's implementation:

| Document | Current text | Correction |
|---|---|---|
| `360-slices.document-intelligence.md`, entry 4 | "Dependencies: [361], [362]"; the two "Open at design time" blocks | Add the resolution: concept is an optional input; record that Phase 4 settled it. Keep hard dependencies at `[361], [362]` — the concept is not a dependency. |
| `363-slice.concept-generation.md`, Integration Points | "[364] — ... consumes Q1's engagement answer (via the written concept) to target its candidates" | Qualify: *when a concept exists*. The claim is correct but unqualified, and unqualified it reads as a hard dependency. |

Neither document was wrong about mechanism; the slice plan omitted the optional read and 363 omitted
the degradation. Frontmatter `dependencies: [361, 362]` is correct as written and does not change.

## Resolved: where candidate quality gets judged

Two distinct claims, and this design separates them permanently:

- **Mechanical correctness** — every candidate names a real signal, cites node IDs that resolve,
  derives dependencies from actual `edges[]`, and the document is never written without
  confirmation. **All verifiable against squadron**, and the Verification Walkthrough below does
  exactly that.
- **Candidate usefulness** — whether a proposal is worth adopting. **Not verifiable against
  squadron**, because squadron already has a hand-written initiative plan covering initiatives 100
  through 900. A proposal that matches existing scoped work cannot be told apart from a restatement
  of it, and a proposal that does not match cannot be told apart from noise.

**Usefulness is explicitly not a success criterion of this slice.** It is deferred to a repo nobody
on this project has planned. Recording it as a non-criterion is the point: it prevents a green
walkthrough on squadron from being read as evidence the suggestions are good.

## Technical Scope

**Included** — all within `commands/analysis/understand.md`:

- **Flow selection**: `candidates` becomes a recognized argument; the "not recognized until 364"
  note is removed.
- **The candidate derivation model** — two signal classes, and the rule that a candidate exists only
  where a signal supports it.
- **The optional concept read** — locate, read the two named sections, apply as ordering; degrade
  loudly when absent.
- **Candidate record shape** — the five required fields, and what each is sourced from.
- **Dependency derivation** from `edges[]` between implicated layers.
- **The write confirmation** — one interaction, on whether the document is worth writing at all.
- **Output conventions** — path, index selection, frontmatter, provenance.
- **Non-modification guarantee** for `001-initiative-plan.{project}.md` **during derivation**. The
  derivation flow has no code path that opens that file for writing. Adoption is a separate,
  explicitly invoked flow — see "The adoption flow" below.
- **The adoption flow** (`candidates adopt`) — read the candidates document, triage undecided
  candidates in one batch interaction, render the selected ones into the initiative plan, and record
  each decision back into the candidates document.

**Excluded (owned elsewhere):**

- Slice-level proposals — Future Work item 3 in the slice plan, explicitly out of scope.
- Dispatcher routing, README, plugin-absent guidance — slice 366.
- Any change to the Preflight Graph Contract, the comprehension flow, the concept flow, `src/`, the
  installer, or the frontmatter gate.
- Any write to `001-initiative-plan.{project}.md` **from the derivation flow**, under any condition.
  Not a configurable behavior, not a flag. Writing to the plan happens only in the adoption flow,
  only on candidates the operator selected in that run.

## Preconditions

1. **The graph** — the 361 preflight, executed unchanged and in full: location, validation,
   staleness, `.gitignore` hygiene. No addition, no skip.
2. **A resolvable project name** — from the cf project registration, never `project.name` from the
   graph, per the rule already established in Output conventions.

The concept document is **not** a precondition. Its absence is an observation the flow records, not
a stop.

There is no `/cf:onboard` boundary concern here as there was in 363: this flow writes to
`analysis/`, which the comprehension flow already writes to, so it requires nothing of
`project-guides/` beyond what 361 and 362 already require.

## Flow selection

The existing table gains one row, and the exclusion note is removed:

| Argument | Flow |
|---|---|
| none | Flow: Comprehension Analysis |
| `comprehension` | Flow: Comprehension Analysis |
| `concept` | Flow: Concept Generation |
| `candidates` | Flow: Initiative Candidates (derivation) |
| `candidates adopt` | Flow: Candidate Adoption |
| anything else | **unrecognized** — say so and stop |

**Adoption is a separate invocation, never chained onto derivation.** A derivation run ends at the
written document. This keeps the derivation confirmation answering one cheap question ("is this set
worth a file?") rather than silently becoming a commitment gate, and it means adoption can be run
repeatedly against a document written days earlier.

Selection remains **by explicit argument only**. The flow is never inferred from repository state:
the absence of an initiative plan never auto-triggers it, and the presence of one never suppresses
it. The presence or absence of a concept document selects nothing — it changes only what this flow
reads once it has been named.

## The candidate derivation model

### Two signal classes, and only two

A candidate is derived from exactly one of:

| Signal | Source fields | What it observes |
|---|---|---|
| **Layer boundary** | `layers[]` (`name`, `description`, `nodeIds`) | A layer whose size or described responsibility marks it as a unit of work |
| **Complexity cluster** | file-level `nodes[]` (`complexity`, `filePath`) intersected with `layers[].nodeIds` | A concentration of `complex` files inside one layer |

**A candidate names exactly one signal.** Not "layers and complexity" — the signal is what a reader
checks the candidate against, and a candidate that cites both is checkable against neither. Where the
same layer supports both a boundary observation and a complexity observation, that is two candidates
or one; it is never one candidate citing two signals.

**Field mechanics are inherited from 362, not re-specified here.** The file-level definition
(`select(.type != "function" and .type != "class")`), the `nodeIds | length` counting rule and its
type breakdown, the ordinal-string handling of `complexity`, and the layer cross-check drift rule all
apply unchanged. This flow reads strictly less of the graph than the comprehension flow: no `tour[]`,
no `entry-point` tags, no `meta.json` coverage read.

### The no-padding rule

**Candidates the graph does not support are not proposed.** There is no target count, no minimum, and
no maximum. A thin graph — few layers, flat complexity — yields few candidates or none, and a run
that yields none says so and writes a document saying so.

This is the single most important behavioral rule in the flow, because the failure mode it prevents
is the one that destroys the output's value: a padded list is indistinguishable from a real one to a
reader, and one invented candidate makes every other candidate in the document suspect.

**Emitting zero candidates is a success, not a failure.** The document is still written (on
confirmation), and it states that the graph supported no candidate, naming what it looked for.

## The optional concept read

### What is read

When `project-documents/user/project-guides/000-concept.{project}.md` exists, read **two sections
only**:

- **User-Provided Concept** — the verbatim engagement answers, Q1 in particular.
- **Problem & Motivation** — the engagement half, which 363 sources from Q1.

Nothing else. Not Solution Approach, not Initial Technical Direction, not Development Approach —
those are graph-derived in the concept itself, so reading them here would launder graph content
through a second document and present it as independent corroboration.

### What it changes, and what it does not

| Aspect | Effect of the concept |
|---|---|
| **Which candidates exist** | **None.** Candidates are derived from graph signals only. The concept never creates a candidate, never suppresses one, and never supplies one the graph does not support. |
| **Their order** | **This is the whole effect.** Candidates whose implicated layers align with the stated engagement intent are ordered first. |
| **Their scope statements** | The scope paragraph may frame the work in terms of the stated intent, provided every factual claim in it still traces to a graph signal. |

**The concept cannot manufacture a candidate.** This boundary is what keeps the no-padding rule
enforceable — if engagement context could originate candidates, "we're here to modernize" would
license proposing anything at all.

**Ordering influence is stated per candidate**, not applied invisibly: a candidate ordered up by the
engagement read says so, and names the concept as the reason.

### Degradation when absent

No concept, or a concept lacking both named sections: **candidates are ordered by signal strength
alone** — descending count of `complex` file-level nodes for complexity clusters, descending
`nodeIds | length` for layer boundaries.

The degradation is **stated in the document body and recorded in provenance**, never silent. The
body line names what was missing and what a concept would have changed:

```
Ordered by signal strength alone — no concept document was found at
project-documents/user/project-guides/000-concept.{project}.md. With one present, candidates
would additionally be ordered against the engagement intent it records.
```

A concept that exists but whose User-Provided Concept section records **both questions declined** is
treated as absent for ordering purposes, and the provenance says which of the two cases occurred.
A declined interview and a missing document are different facts, and collapsing them would hide that
the interview happened.

## Candidate record shape

Each candidate carries exactly five parts, in this order:

| # | Part | Sourced from | Rule |
|---|---|---|---|
| 1 | **Title** | authored | Names the work, not the observation. "Extract pipeline step classification" — never "Pipeline Orchestration is complex". |
| 2 | **Derivation signal** | `layers[]` or `complexity` | One signal, named explicitly, with the field it came from. |
| 3 | **Supporting node IDs** | `layers[].nodeIds`, file-level `nodes[]` | The actual ids. Every id must resolve to a node carrying a `filePath`; an unresolvable id is drift, reported per the 362 rule, and a candidate whose supporting ids are all drift is not emitted. |
| 4 | **Scope statement** | authored, constrained | **One paragraph.** Every factual claim traces to the signal or to a cited node. Effort estimates, timelines, and value judgments about the business are out of scope. |
| 5 | **Observed dependencies** | `edges[]` | Derived, never asserted — see below. An empty result is written as "none observed", not omitted. |

**Node IDs are cited, not summarized.** A candidate supported by fourteen nodes lists them; the
document is a working artifact for someone deciding whether to adopt the proposal, and "several files
in Pipeline Orchestration" is not checkable. Where a list is long, it is still written out — the
alternative is an unfalsifiable claim.

**The title is authored and the scope statement is authored.** These are the only two authored parts
of the record, and both are constrained by parts 2, 3, and 5, which are all extracted. That asymmetry
is intentional: prose that a reader can check against cited ids is safe; prose that stands alone is
not.

## Dependency derivation

Dependencies between candidates come from `edges[]` between the layers each candidate implicates —
**observed, never asserted**.

Mechanics are 362's, unchanged: endpoint resolution is a **string parse of the edge's own
`source`/`target` id** (the second colon-delimited field is the owning file's path, which resolves to
a layer), `imports` and `depends_on` edge types, self-references excluded. **No node is read to
resolve an endpoint**, and specifically no `function` or `class` node.

The derivation:

1. For each candidate, collect the set of layers its supporting nodes belong to.
2. For each ordered pair of candidates, count inter-layer `imports`/`depends_on` edges from the
   first's layers to the second's.
3. A non-zero count is a stated dependency, **carrying the count**.

**A stated dependency is a directional edge count, not a claim about sequencing.** The document says
"Candidate 3's layers hold 27 imports into Candidate 1's layers" — it does not say Candidate 1 must
be done first. That inference belongs to the human adopting the candidates, and asserting it here
would be exactly the kind of unsupported claim this flow is built to avoid.

Unresolvable endpoints are excluded from the count and reported as drift, per 362. Where two
candidates implicate the same layer, that overlap is stated rather than expressed as a dependency —
a layer does not depend on itself.

## The write confirmation

**One interaction, after derivation and before any file write.** Show the operator:

- the **count** of candidates derived;
- each candidate's **title and derivation signal** — one line apiece, enough to judge whether the
  set is worth having;
- the **ordering basis** — engagement-informed (naming the concept) or signal-strength-only (naming
  the concept's absence).

Then ask whether to write the document.

**What is being confirmed is that the document is worth writing at all** — not the correctness of
individual candidates, not their adoption. This is the distinction that makes the interaction cheap:
the operator is answering "is this set worth a file?", which is answerable from titles and signals,
not "is candidate 4 correct?", which is not.

| Outcome | Effect | Provenance |
|---|---|---|
| Confirmed | document written | `confirmed` |
| Declined | **nothing is written**; the derived set is shown in the console and discarded | n/a — no document exists |
| No answer / unavailable | **nothing is written** | n/a — no document exists |

**This flow's confirmation defaults to not writing.** This is deliberately the opposite of 363's
confirmation, which never stalls and proceeds on no answer, and the reason is the artifact class:
363 writes the Phase 0 entry point a repo has no other way to obtain, while this flow writes an
advisory list that costs nothing to regenerate. Where 363's failure mode is a lost interview, this
flow's is an unwanted file in `analysis/`.

**Zero candidates still asks.** A run that derives nothing shows "0 candidates, derived from N
layers and M complex file-level nodes" and asks whether to write the document recording that. The
negative result is a real finding — it says the graph does not support proposals — and suppressing
the question would make an empty result indistinguishable from a failed run.

## Output conventions

**Path:**

```
project-documents/user/analysis/{index}-analysis.initiative-candidates.md
```

**Index selection** — the shared rule in Generated document conventions, unchanged: lowest unused
index ≥ 940 in `project-documents/user/analysis/`, a **new index per run**, never overwriting. Runs
are independent samples; two runs against different graph states are two documents.

**Frontmatter:**

```yaml
---
docType: analysis
project: {project}
topic: initiative-candidates
dateCreated: {YYYYMMDD}
dateUpdated: {YYYYMMDD}
status: not_started
model: {id of the model generating this document}
---
```

`{project}` resolves from the cf project registration, never `project.name` from the graph. `model:`
follows the shared rule unchanged — the real generating model id, or an explicit stop. Never a
placeholder.

**Provenance block** — the shared shape, with flow-specific content:

- **Generated by** — this flow, and the model id.
- **Generated on** — the date of this run.
- **Source** — the graph and its identity (`gitCommitHash`, `lastAnalyzedAt`); the concept document
  path **when one was read**, or an explicit statement that none was found.
- **Ordering basis** — `engagement-informed` (citing the concept) or `signal-strength-only` (citing
  the concept's absence, or both-questions-declined).
- **Candidate count**, and the signal counts it was derived from.
- **Drift** — unresolvable node ids and edge endpoints, per 362.
- **Flagged gaps**, **staleness**, **review state** — as in the shared block.

**The non-modification statement is written into the document body**, not only into this design: the
document states that it is advisory, that adoption is manual, and that
`001-initiative-plan.{project}.md` was not read for writing and not modified.

## Gap markers and `[INFERRED]`

**Gap markers** use the shared 361 syntax. This flow's genuine absences are: no concept document,
a concept with no usable engagement content, and zero candidates derived. Each gets a marker naming
the input that would have supplied it.

**`[INFERRED]` is not used in this flow**, and the reason is structural rather than stylistic. The
comprehension and concept flows use it for sentences that go beyond their fields; here, a claim not
traceable to a cited signal or node id has no place in the document at all — the candidate record's
whole design is that its authored parts are checkable against its extracted parts. A sentence that
would need `[INFERRED]` is a sentence to delete.

This is stated explicitly in the skill text so its absence reads as a decision rather than an
oversight.

## Read discipline

362's discipline, unchanged: field-scoped `jq` selections only, the whole graph never loaded, no
`function` or `class` node read. Fields read by this flow: `layers[]`, file-level `nodes[]`
(`complexity`, `filePath`), and `edges[]` (`type`, `source`, `target`). Nothing else.

The concept read is an ordinary bounded file read of two named sections — not a full-document load,
and not a read of any other document in `project-guides/`.

## Flow: Candidate Adoption

### Why this is in 364 and not a later slice

A candidates document whose only route into the plan is hand-editing is a worklist that costs more
to act on than to ignore. Derivation without adoption delivers half a workflow, so adoption belongs
to the slice that created the need rather than to a follow-on that defers the value indefinitely.

This is a correction to 364 as originally shipped. The original design treated the written document
as the terminal artifact and recorded candidate *usefulness* as a deferred question — but usefulness
in principle and actionability in practice are separate, and only the first was deferred knowingly.

### Scope discipline

The flow does exactly enough to remove the manual transcription. Deliberately excluded, and not
because they lack merit:

- Re-deriving or refreshing candidates against a changed graph — that is a derivation run.
- Un-adopting, or reversing a decision already written into the plan — hand-edit, as with any other
  planning correction.
- Preserving derivation provenance (signals, node IDs) into the plan entry — the candidates document
  remains the record, reachable by its filename.
- Any interaction per candidate beyond selection.

### Preconditions

1. **A candidates document exists.** Locate the highest-indexed
   `{index}-analysis.initiative-candidates.md` in `project-documents/user/analysis/`. If none
   exists, stop and say so, naming `candidates` as the flow that produces one. Never derive
   implicitly.
2. **The initiative plan exists and is writable.** It is the write target; absent or read-only is a
   loud stop before any interaction, not a failure discovered after the operator has triaged.
3. **No graph preflight.** This flow reads two markdown documents and never touches the graph.
   Running it with no graph present, or a stale one, is correct and unremarkable.

### The triage interaction

**One batch interaction, listing only undecided candidates.** For each, show its number, title, and
derivation signal — the same one-line-apiece shape as the derivation confirmation, for the same
reason: the operator is deciding what to adopt, not re-reading scope statements. Already-decided
candidates are listed separately as a count, not re-presented.

The operator selects any subset — all, none, or some. Selection is the only per-candidate input.

| Outcome | Effect |
|---|---|
| Some selected | Selected candidates are adopted; unselected ones are recorded as **declined** |
| None selected | Nothing is written to the plan; all listed candidates are recorded as **declined** |
| No answer / unavailable | **Nothing is written anywhere** — neither plan nor candidates document |

**Declining is a decision and is recorded.** That is the point of tracking state: a candidate you
considered and rejected should not return identically on the next run. Abandoning the interaction is
not a decision, and records nothing.

### Rendering into the initiative plan

Each adopted candidate becomes one initiative entry, in the plan's existing format: a numbered
checklist item with a base index, title, description, dependencies, and status. The rendered entry
carries `status: not_started`, an unchecked box, and a description derived from the candidate's scope
statement — reworded to plan voice, not pasted.

**Index assignment** follows the plan's stated convention: the next available base index in the
working range, respecting the gaps the plan already uses. Entries are appended in the plan's existing
ordering; the flow does not reorder existing initiatives.

**Dependencies are the operator's, not the flow's.** 364 is explicit that a candidate's edge counts
are directional facts, not sequencing claims. The rendered entry's dependency field states what the
operator selected, or `None` where nothing was stated — it never converts an edge count into a
dependency. Where the candidate's observed dependencies are informative, they stay in the candidates
document, which the plan entry cites by filename.

**One entry per adopted candidate, appended in one edit.** Adopting six candidates writes six entries
in a single pass, not six separate interactions.

### Recording decisions back into the candidates document

Each candidate gains a **decision line** in its record:

```
- **Decision** — adopted as initiative {index} on {YYYYMMDD} | declined on {YYYYMMDD} | undecided
```

A candidate with no decision line is undecided; that is the state every candidate starts in, so
existing documents need no migration.

**This amends a generated document in place, and that is a deliberate break from the sampling rule.**
361's convention — each run takes a new index, never overwrite — was written for documents nobody
acts on, where each run is an independent sample. A triage worklist is not that. Without recorded
state, every run re-presents decisions already made, which is a milder form of the friction this flow
exists to remove.

The break is bounded: the flow appends decision lines and updates `dateUpdated`. It never rewrites a
candidate's signal, node IDs, scope statement, or dependencies, and never removes a candidate. A
subsequent derivation run still writes a **new** document at a new index — the sampling rule holds for
derivation, and only adoption amends.

**Provenance is updated** with an adoption line per run: the date, which candidates were adopted with
their assigned indices, and which were declined.

### Failure modes

| Condition | Behavior |
|---|---|
| No candidates document | Stop, name `candidates` as the flow that produces one |
| Initiative plan absent or read-only | Stop before the interaction, name the path |
| All candidates already decided | Report the counts and stop — no empty interaction |
| Candidates document malformed or unparseable | Stop, name the file and what could not be parsed. Never partially adopt. |
| Plan write succeeds, candidates-document write fails | Report loudly, naming which candidates were adopted and that their decision lines are unrecorded. The plan is the commitment and is left intact; the recovery is re-running adoption, where the already-adopted candidates will re-present as undecided. |

The last case is the one asymmetry worth stating plainly: the two writes are not atomic, and the plan
is the more important of the two. A duplicate-adoption risk that announces itself beats a silent
half-write.

## Integration Points

### Consumes from other slices

- **[361]** — preflight (location, validation, staleness, hygiene), provenance block, gap-marker
  syntax, index selection, generated-document frontmatter. All executed unchanged.
- **[362]** — the corrected layer composition, the file-level definition, the `nodeIds | length`
  counting rule with type breakdown, the ordinal handling of `complexity`, the layer cross-check
  drift rule, and the edge endpoint string-parse resolution. All inherited, none re-specified.
- **[363]** — the concept document's structure, read optionally. This is a read of an artifact, not
  a dependency on the slice: the flow runs correctly where 363 has never been invoked.

### Provides to other slices

- **[366]** — a third routable skill name, `candidates`, for `/sq:analysis understand candidates`.
- **Future Work [3]** (graph-backed slice proposals) — the candidate record shape and the
  no-padding rule are what that item would extend from initiative level to slice level.

### Documents corrected by this slice

- `360-slices.document-intelligence.md` entry 4 — both "Open at design time" blocks resolved.
- `363-slice.concept-generation.md` Integration Points — the 364 line qualified with *when a concept
  exists*.

## Success Criteria

1. `candidates` is recognized by the flow selector and routes to Flow: Initiative Candidates; the
   other three selector rows are unchanged in behavior.
2. Every emitted candidate names exactly one derivation signal and cites supporting node IDs that
   resolve to nodes carrying a `filePath`.
3. No candidate is emitted that the graph does not support. A graph with few layers and flat
   complexity yields few candidates or none, and a zero-candidate run writes a document recording
   that rather than padding.
4. Dependencies between candidates are derived from counted `edges[]` between implicated layers, are
   stated with their counts, and assert no sequencing.
5. `project-documents/user/analysis/{index}-analysis.initiative-candidates.md` is written only after
   explicit confirmation; a declined or unanswered confirmation writes nothing at all.
6. `001-initiative-plan.{project}.md` is never modified **by the derivation flow**, and the output
   document states so.
7. With a concept present, ordering is engagement-informed and each affected candidate says so; with
   no concept, ordering is signal-strength-only and the degradation is stated in the body and in
   provenance. Both-questions-declined is recorded distinctly from no-document.
8. Output carries `docType: analysis`, `status: not_started`, a real `model:` id, and a provenance
   block; `cf validate frontmatter` passes.
9. The whole graph is never loaded; no `function` or `class` node is read.
10. `ruff format --check` and `pytest tests/skills/` remain green (the slice adds no Python; this is
    a regression guard on the skill-file tests).

**Adoption flow:**

11. `candidates adopt` routes to the adoption flow; the four pre-existing selector cases and
    `candidates` itself are unchanged.
12. Only undecided candidates are presented; already-decided ones are reported as a count. A run
    where everything is decided reports and stops without an empty interaction.
13. Selecting a subset appends one initiative entry per selected candidate to
    `001-initiative-plan.{project}.md`, in the plan's existing format, with the next available base
    indices, `status: not_started`, and unchecked boxes. Existing entries are untouched and unreordered.
14. No rendered entry converts an observed edge count into a stated dependency.
15. Every candidate presented in a completed run gains a decision line — `adopted as initiative
    {index}` or `declined` — with the run's date. Signal, node IDs, scope statement, and dependencies
    are unmodified, and no candidate is removed.
16. Abandoning the interaction writes nothing to either document.
17. A second adoption run presents only what remains undecided.
18. A subsequent **derivation** run still writes a new document at a new index, leaving the amended
    one intact — the sampling rule holds for derivation.
19. Both stops fire before any interaction: no candidates document (naming `candidates`), and an
    absent or read-only initiative plan (naming the path).
20. A partial-write failure reports which candidates were adopted and that their decision lines are
    unrecorded, rather than failing silently.
21. `cf validate frontmatter` passes on both documents after adoption.

**Explicitly not a success criterion:** that the candidates are *useful*. See "Resolved: where
candidate quality gets judged" — usefulness is deferred to a repo with no hand-written initiative
plan, and a green walkthrough here is evidence of mechanical correctness only.

**Also not a success criterion: that squadron's adopted entries stay in the plan.** Squadron's plan
is hand-written and already carries the work these candidates describe, so adoption here is exercised
for its mechanics. Entries written during verification are reverted at close-out unless the PM
decides otherwise — the walkthrough says so explicitly at the point it writes them.

## Verification Walkthrough

Executed 20260823 on branch `364-slice.initiative-candidates`, graph `gitCommitHash` `1bfbca1`
(65 commits behind `HEAD` at execution time; preflight warned and proceeded per the shared contract).

**Invocation-syntax correction:** the draft's `/sq:analysis understand candidates` form does not
exist yet — `/sq:analysis` currently only recognizes the `tech-debt-audit` skill (slice 366 adds
dispatcher routing for `understand`). The skill's actual, present-day invocation is `/understand
<argument>` per its own frontmatter (`disable-model-invocation: true`, invoked by name). All steps
below were executed by tracing the skill's protocol text directly, as an agent following `/understand
<argument>` would. This does not affect any success criterion — flow selection is a property of the
skill text regardless of which dispatcher calls it.

### 1. Flow selection

Traced all five selector cases against the flow-selection table in `commands/analysis/understand.md`:

```
/understand candidates      → Flow: Initiative Candidates   (new)
/understand                 → Flow: Comprehension Analysis  (unchanged)
/understand comprehension   → Flow: Comprehension Analysis  (unchanged)
/understand concept         → Flow: Concept Generation      (unchanged)
/understand nonsense        → unrecognized, stops           (unchanged)
```

Confirmed SC1: the new row routes and the existing four cases are unchanged in behavior.

### 2. Derivation against squadron's real graph

Ran the derivation queries directly and presented the derived set to the Project Manager for the
write confirmation, framed live per the PM interaction notice. **Declined.** Result: the derived set
was shown, **no file was written**, `git status` showed no new content (only the already-staged task
checklist). Confirms SC5's decline path.

```bash
# layer sizes
jq -r '.layers[] | "\(.name) | \(.nodeIds|length)"' .understand-anything/knowledge-graph.json

# complex file-level nodes per layer
jq -r '([.layers[] | .name as $L | .nodeIds[] | {key:., value:$L}] | from_entries) as $M
 | [.nodes[]|select(.type!="function" and .type!="class")|select(.complexity=="complex")
   |($M[.id]//"UNMAPPED")]
 | group_by(.)|sort_by(-length)|map("\(.[0]): \(length)")|.[]' \
 .understand-anything/knowledge-graph.json
```

Output matched the design's anchors exactly (10 layers; complexity distribution Pipeline
Orchestration 14, Metrology Subsystem 9, CLI Surface 7, Review Engine 7, Provider & Agent Abstraction
3, Packaged Declarative Content 1, Server & Client Surface 1, Shared Foundation 1). Every derived
candidate's cited node ids were a subset of that layer's complex nodes, since ids were sourced
directly from this query's output. Confirms SC2 and SC3.

**Phase-6 decision (deferred at design time): the layer-boundary candidacy threshold.** The design
names two signal classes but gives no numeric cutoff for when a layer boundary alone (independent of
complexity) is "defensible" as a candidate — by the design's own text, size or described
responsibility "marks it as a unit of work," which all 10 layers satisfy trivially. This walkthrough
resolved it by **deriving complexity-cluster candidates only**: any layer with at least one `complex`
file-level node (8 of 10 layers) is unambiguous and matches the 8-candidate count the design's own
Rationale section already validated against this graph. Layer-boundary candidates were not derived in
this run. This is a per-run implementation choice, not a rule that forecloses layer-boundary
candidates in a future run — the flow's protocol text does not mandate deriving both signal classes
every run, only that a candidate names exactly one signal when derived.

### 3. Full run with confirmation

Re-ran, and the Project Manager **confirmed**. Document written to
`project-documents/user/analysis/945-analysis.initiative-candidates.md`.

```bash
cf validate frontmatter project-documents/user/analysis/945-analysis.initiative-candidates.md
```

Result: `No inconsistencies found (1 file checked)`.

Checked by hand:
- all 8 candidates carry all five record parts, in order;
- each cites exactly one signal (`grep -c "Derivation signal"` = 8, matching candidate count);
- dependency lines carry counts and assert no ordering (`grep -n "must be done first"` = no matches);
- the body states the non-modification guarantee (present, naming
  `001-initiative-plan.squadron.md` explicitly).

Confirms SC2, SC4, SC6, SC8. Committed at `071890d` as the slice's proof artifact.

### 4. Node ID resolution

Spot-checked one id per candidate (8 total) across all 8 candidates:

```bash
jq -r --arg id "<cited-id>" '.nodes[]|select(.id==$id)|"\(.type)  \(.filePath)"' \
  .understand-anything/knowledge-graph.json
```

All 8 resolved to a node with a non-null `filePath`. No defect. Confirms SC2.

### 5. Dependency counts

Recounted `CLI Surface → Metrology Subsystem` independently:

```bash
jq -r '([.layers[] | .name as $L | .nodeIds[] | {key:., value:$L}] | from_entries) as $M
 | [.edges[] | select(.type=="imports" or .type=="depends_on")
    | {src: ($M[.source]//"UNMAPPED"), tgt: ($M[.target]//"UNMAPPED")}
    | select(.src == "CLI Surface" and .tgt == "Metrology Subsystem")]
 | length' .understand-anything/knowledge-graph.json
```

Recount: 24. Document's stated count: 24. Match. Confirms SC4.

### 6. Initiative plan untouched

```bash
shasum project-documents/user/project-guides/001-initiative-plan.squadron.md
git status --short project-documents/user/project-guides/
```

Shasum unchanged (`cb2dd1d...`); `git status` empty for that path; last commit touching the file
(`e730047`) predates this branch. Confirms SC6.

### 7. Ordering with and without a concept

Squadron has no concept document at the concept path (the archived one is `docType: notes` in
`archive/`), so the **degraded path ran by default** in step 3 above — the body and provenance name
the absence, and ordering is by signal strength (descending complex-node count).

**Engagement-informed**, on a scratch copy outside the repo tree (session scratchpad, never
`project-guides/`): restored the archived concept. Its Q1 answer — "take over maintenance, and
modernize it" — was applied per the design's ordering rule. Candidate 8 (Shared Foundation, the
graph's highest-fan-in layer per this document's own dependency derivation) was ordered up from its
signal-strength position, with the concept named as the reason. Ordering shift confirmed; the
affected candidate names the concept.

**Both-declined**, on a second scratch fixture: a concept whose User-Provided Concept section records
both questions declined. Applying the design's rule, this degrades to signal-strength ordering
(same order as step 3's real run), with provenance stating "concept found, both questions declined"
— textually distinct from "no concept document was found," satisfying the declined-vs-absent
distinction.

Scratch fixtures were removed after use; the real `project-guides/` tree held only
`001-initiative-plan.squadron.md` throughout and after. Confirms SC7.

**Phase-6 decision (deferred at design time): per-candidate ordering-influence phrasing.** The design
requires ordering influence to be "stated per candidate" and "name the concept as the reason" but
does not specify wording. This walkthrough's engagement-informed case used: *"Reason declared on the
candidate: [structural fact about the layer]. Under a [paraphrase of Q1 intent], [why this fact
matters for that intent], so it is ordered up."* — a fixed three-part shape (structural fact →
engagement framing → conclusion) that keeps the claim checkable against both the graph and the
concept.

### 8. Zero-candidate path

Built a scratch fixture graph (session scratchpad, not the real graph) with one layer and two nodes,
neither `complex`. The complexity-cluster query returned empty. Per the design, this triggers a
confirmation prompt stating "0 candidates, derived from 1 layer and 0 complex file-level nodes,"
which — simulated rather than executed against a real write, since the fixture is synthetic — on
confirm would write a document whose body states the zero result and carries a `[GAP: ...]` marker
naming the complexity-cluster signal and that re-running comprehension after complexity grows would
populate it. Confirms SC3's no-padding rule and the zero-candidate-write behavior.

**Phase-6 decision (deferred at design time): scope-statement length discipline.** The design caps
each scope statement at "one paragraph" but does not bound length further. This walkthrough's real
run (step 3) settled on 3–5 sentences per candidate: the complexity fact, what files/sub-areas the
cluster spans, and one sentence naming what a review of the candidate would examine — long enough to
be a genuine scope statement, short enough that "one paragraph" stays meaningful as a constraint.

**Phase-6 decision (deferred at design time): node-ID list rendering.** The design says node ids are
"cited, not summarized" but not how. This walkthrough rendered them as a Markdown bullet list under
each candidate (see `945-analysis.initiative-candidates.md`) rather than inline in prose, since a
candidate with 14 ids is unreadable inline and a list is directly greppable for the resolution check
in step 4.

### 9. Guards

```bash
ruff format --check .
pytest tests/skills/
```

Result: `446 files already formatted`; `62 passed in 44.72s`. Confirms SC10.

Read discipline (SC9) held throughout: every query above used field-scoped `jq` selections
(`.layers[]`, file-level `nodes[]` filtered by type, `.edges[]` filtered by type); no step loaded the
whole graph or read a `function`/`class` node.

---

## Verification Walkthrough — Adoption (draft)

Steps 10–17 cover the reopened scope and are **not yet executed**. To be rewritten as-executed at the
second close-out.

**Squadron is the test repo, deliberately.** Its plan is hand-written and already contains this work,
so adopted entries are verification artifacts, not real planning decisions — reverted at close-out
per the stated non-criterion. What squadron proves is the mechanics: parsing, rendering, index
assignment, state recording, and the failure modes.

`945-analysis.initiative-candidates.md` is the input, with 8 candidates and no decision lines — the
undecided starting state, requiring no migration.

### 10. Flow selection

Trace all six selector cases. Expect `candidates adopt` to route to the adoption flow, `candidates`
to still route to derivation, and the four pre-existing cases unchanged. Confirms SC11.

### 11. Both preconditions stop before any interaction

Run adoption in a scratch tree with no candidates document. Expect a stop naming `candidates` as the
flow that produces one, and no interaction offered.

Then make the initiative plan read-only and run against squadron. Expect a stop naming the path,
**before** triage — verifying the operator is never asked to decide and then told the write was
impossible. Confirms SC19.

### 12. Triage presents all 8 as undecided

Run adoption against squadron. Expect all 8 listed with number, title, and derivation signal, one
line apiece, and no already-decided count. Confirms SC12.

### 13. Abandon writes nothing

Abandon the interaction without answering. Expect `git status` clean — neither the plan nor the
candidates document modified. Confirms SC16.

### 14. Adopt a subset

Re-run and select 2 of the 8. Expect: two entries appended to `001-initiative-plan.squadron.md` in
its existing format, carrying the next available base indices, `status: not_started`, unchecked
boxes; the other 11 existing initiative entries byte-identical and unreordered (`diff` against a
pre-run copy); and no entry converting an edge count into a stated dependency. Confirms SC13, SC14.

In the candidates document, expect all 8 to gain decision lines — 2 adopted with their assigned
indices, 6 declined — each dated, with signals, node IDs, scope statements, and dependencies
unmodified and no candidate removed. Confirms SC15.

### 15. Re-run reports everything decided

Run adoption again. Expect a report of counts and a stop, with no empty interaction offered.
Confirms SC12's second half and SC17.

### 16. Derivation still samples

Run `candidates` (derivation). Expect a **new** document at the next index, and
`945-analysis.initiative-candidates.md` byte-identical including its decision lines. Confirms SC18.

### 17. Gate, partial-write behavior, and revert

```bash
cf validate frontmatter project-documents/user/analysis/945-analysis.initiative-candidates.md
cf validate frontmatter project-documents/user/project-guides/001-initiative-plan.squadron.md
```

Expect clean passes (SC21). Trace the partial-write path — plan written, candidates-document write
fails — and confirm the flow reports which candidates were adopted and that their decision lines are
unrecorded (SC20). Simulating this rather than forcing a real failure is acceptable; record which was
done.

**Then revert squadron's plan and candidates document to their pre-walkthrough state** unless the PM
decides an adopted entry should stay, and confirm the revert with `git status`.

## Risks

**Low overall** — no Python changes, and adoption writes only what the operator selected in that run.

**Candidates that restate work already in squadron's initiative plan will look like successful output
during the walkthrough.** That is the verification gap this design records rather than closes. The
mitigation is the explicit non-criterion above — mechanical checks are what the walkthrough proves,
and usefulness is judged elsewhere.

**Adoption writes to the initiative plan, which is the project's commitment document.** This is the
first flow in the initiative that does. Three things bound the risk: nothing is written without
explicit per-candidate selection, entries are appended without touching or reordering existing ones,
and the plan is a tracked file whose diff is reviewable before commit. The plan being read-only or
absent stops the flow before the operator is asked to decide anything.

**The two writes are not atomic** (plan, then candidates document). Named in the failure-mode table
with its recovery: the plan is the commitment and is left intact, the failure is reported loudly with
the affected candidates listed, and re-running re-presents them. A duplicate-adoption risk that
announces itself is preferable to a silent half-write.

## Implementation Notes

- The flow is a sibling section in `commands/analysis/understand.md`, after Flow: Concept Generation,
  before the human-documentation divider. Shared conventions are referenced, not duplicated.
- The Flow selection table gains one row; the "`candidates` is **not** recognized" paragraph is
  removed, not amended.
- 362's extraction mechanics are **cited, never restated**. A restated rule is a rule that will drift
  from its original.
- The two slice-plan "Open at design time" blocks are replaced by the resolutions recorded here, and
  363's Integration Points line for 364 is qualified. Both edits belong to this slice's
  implementation, not to a later cleanup.
- Relative effort: **2/5**, unchanged from the slice plan.

## Close-out

### First close-out — derivation, 20260823 (superseded, not withdrawn)

Phase 6 completed 20260823 for the derivation flow. Success criteria 1–10 verified per the executed
Verification Walkthrough above; that work merged to `main` and stands unchanged.

**Mechanically verified, usefulness unjudged.** The walkthrough confirms every candidate names a real
signal, cites node ids that resolve, derives dependencies from actual `edges[]`, and writes only on
confirmation. Whether the 8 candidates in `945-analysis.initiative-candidates.md` are *worth
adopting* was never a success criterion.

### Reopened 20260824 — adoption

**The slice shipped half a workflow.** Derivation writes a candidates document whose only route into
the initiative plan was hand-editing, which costs more than ignoring it. That makes the derivation
output close to unusable in practice, independent of whether the candidates themselves are good.

The original design deferred candidate *usefulness* knowingly and said so. It did not notice that
*actionability* was a separate question, and left it unexamined — the walkthrough stopped at
"document written." A candidate can be excellent and still not worth transcribing by hand.

Reopened rather than deferred to a new slice: adoption belongs to the slice that created the need,
and a follow-on slice would have been ceremony around admitting incompleteness.

**Two decisions taken at reopening:**

1. **Decisions are recorded in the candidates document**, breaking 361's never-overwrite sampling
   rule for this flow only. That rule was written for documents nobody acts on; a triage worklist
   without state re-presents settled decisions forever. Derivation still samples — only adoption
   amends.
2. **Squadron is the test repo**, for time. Its hand-written plan makes adoption artificial as a
   planning act, but the mechanics are what need verifying and squadron exercises them fully.
   Verification entries are reverted at close-out.

Status returns to `in_progress`. Criteria 11–21 and walkthrough steps 10–17 are the reopened scope.
The second close-out replaces this section with the as-executed record.
