---
docType: review
layer: project
reviewType: slice
slice: overview-command
targetKind: slice
rulesSource: project
conventionsSource: none
projectRules: []
project: squadron
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/365-slice.overview-command.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261231
dateUpdated: 20261231
reviewedSha: 67bca34bf7db20484bbc05be1a20251dccf00ab4
reviewedBlob: ff7a91b21931bd89acbee91dd3db5fada8a80fb1
reviewedBlobCurrent: false
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 58
injected:
  - key: input
    path: "project-documents/user/slices/365-slice.overview-command.md"
    chars: 29307
    sha256: e05c4f296af725f0561513a991a36ed5c4a9a9543de9c0a64a81c69780da55a8
    whole: true
  - key: against
    path: "project-documents/user/architecture/360-arch.document-intelligence.md"
    chars: 31286
    sha256: b57aad69572a2bff583edd783e31a9f472c692f6b2c38bec13b27c30b27d911a
    whole: true
filesRead:
  - "src/squadron/data/capabilities.toml"
  - "tests/test_capabilities.py"
  - "tests/docs/test_agent_overview_page.py"
  - "tests/docs/test_capability_texts.py"
  - "commands/sq/onboard.md"
  - "commands/agents/sq-onboard/SKILL.md"
  - "commands/analysis/understand.md"
  - "commands/sq/review.md"
  - "tests/docs/capability_texts.py"
  - "project-documents/user/project-guides/001-initiative-plan.squadron.md"
  - "tests/cli/test_onboard_surfaces.py"
  - "tests/cli/test_command_gate_text.py"
  - "src/squadron/cli/commands/overview.py"
  - "tests/cli/test_overview.py"
  - "tests/cli/test_install_commands.py"
  - "src/squadron/documents/schema.py"
  - "project-documents/user/architecture/360-slices.document-intelligence.md"
  - "tests/mcp_server/test_instructions.py"
searches:
  - "list_files commands/**/*.md in ."
  - "list_files tests/**/*.py in ."
  - "grep disable-model-invocation|^---$ in /Users/manta/source/repos/manta/squadron/commands"
  - "grep test_onboard_surfaces|test_overview_surfaces|test_install_commands|overview in /Users/manta/source/repos/manta/squadron/tests"
  - "grep onboard|overview|sq/review\\.md|expected in /Users/manta/source/repos/manta/squadron/tests/cli"
  - "list_files {src/squadron/cli/commands/overview.py,src/squadron/cli/commands/onboard*.py,src/squadron/cli/commands/install.py,src/squadron/documents/schema.py,src/squadron/cli/commands/onboard/*.py,tests/cli/test_install*.py,tests/cli/test_overview*.py,tests/cli/*onboard*} in ."
  - "grep --ide|--receipts-dir|--local|bundle_subdirs|def install_commands|def _install|commands/|\\.md in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/install.py"
  - "grep EXPECTED_FILES|EXPECTED_COMMANDS|def test_.*(twin|drift|agents|claude) in /Users/manta/source/repos/manta/squadron/tests/cli/test_install_commands.py"
  - "grep 365|overview|Future Work 1|emphasis in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/360-slices.document-intelligence.md"
  - "grep retroactive|000-concept|-slices\\.|sq:overview|handoff in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files project-documents/user/**/*.md in ."
  - "grep instructions|capabilit in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^## |^#  in /Users/manta/source/repos/manta/squadron/README.md"
  - "grep sq:|onboard|^## |^-  in /Users/manta/source/repos/manta/squadron/docs/AGENT-OVERVIEW.md"
  - "list_files {CHANGELOG.md,pyproject.toml,.gitignore,.understand-anything/*,project-documents/user/analysis/*,project-documents/user/project-guides/*,tests/mcp_server/*.py} in ."
  - "grep overview|capabilit|OVERVIEW in /Users/manta/source/repos/manta/squadron/src/squadron/mcp_server"
  - "grep understand|\\.trash|gitignore in /Users/manta/source/repos/manta/squadron/.gitignore"
  - "grep ^version|requires-python|pyright|\\[tool\\.ruff|\\[dependency-groups\\]|^\\[tool\\.pyright in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep ^## |receipts|--local|--ide|install-commands in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "grep disable-model-invocation in /Users/manta/source/repos/manta/squadron"
  - "grep Development Approach|Problem & Motivation in /Users/manta/source/repos/manta"
  - "grep ADOPT|HANDOFF|adoption-incomplete|def decide|def _next in /Users/manta/source/repos/manta/squadron/src/squadron/onboard"
  - "grep receipts-dir|--local in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "list_files project-documents/**/*000-concept* in ."
  - "list_files project-documents/user/architecture/{380,400,420,440}-slices*.md in ."
  - "grep receipts in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "grep Open Questions|^##  in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/440-arch.brownfield-adoption.md"
  - "grep ^#{1,4}  in /Users/manta/source/repos/manta/squadron/project-documents/ai-project-guide/project-guides/guide.ai-project.000-concept.md"
  - "grep \\[x\\]|\\[ \\]|[Ss]tatus|complete in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture"
  - "grep disable-model-invocation in /Users/manta/source/repos/manta/squadron/tests/cli/test_install_commands.py"
  - "grep ^name = |^\\[project.scripts\\]|^sq =  in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep retroactive in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture"
  - "grep retroactive in /Users/manta/source/repos/manta/squadron/project-documents/ai-project-guide"
  - "grep force-include|commands|data|bundled|\\[tool\\.hatch in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep def get_commands_source|bundled_path|commands in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/install.py"
sectionsInDocument: 38
sectionsCovered: 27
sectionsNotCovered:
  - "D1 \u2014 One self-contained instruction, in both command files"
  - "D2 \u2014 The name stays `/sq:overview`, beside `sq overview`"
  - "D3 \u2014 Where each field comes from"
  - "D4 \u2014 Three stops"
  - "D5 \u2014 `Status:` alone says how far an initiative is"
  - "D6 \u2014 Plain words, the project's own terms"
  - "D7 \u2014 Only planning documents are read"
  - "D8 \u2014 What the tests cover"
  - "D9 \u2014 An agent may start it, but only when the user asks"
  - "D10 \u2014 Without an initiative plan, the slice plans are the plan"
  - "D11 \u2014 Onboarding mentions the command and does not run it"
effort: xhigh
turns: 59
promptTokens: 2583084
cachedTokens: 2355826
cacheWriteTokens: 227224
completionTokens: 142101
durationSeconds: 583.2
costUsd: 0.607119
costBasis: provider
squadronVersion: 0.26.16
findings:
  - id: F001
    severity: concern
    category: consistency
    summary: "D9 puts frontmatter above the `does` sentence, which the capability checker rejects"
    location: "project-documents/user/slices/365-slice.overview-command.md:265-267"
  - id: F002
    severity: concern
    category: testability
    summary: "D8's \"no other difference\" rule conflicts with the Codex ban on argument substitution"
    location: "tests/cli/test_install_commands.py:577-584"
  - id: F003
    severity: concern
    category: dependencies
    summary: "Slice 361 is consumed but not declared"
    location: "project-documents/user/slices/365-slice.overview-command.md:6"
  - id: F004
    severity: concern
    category: walkthrough
    summary: "Walkthrough step 5 needs a sibling repository and an unexplained route to the adopt step"
    location: "project-documents/user/slices/365-slice.overview-command.md:472-491"
  - id: F005
    severity: concern
    category: failure-handling
    summary: "Step 6's copy check skips validation silently after a killed run, and leaves the copy in the repository"
    location: "project-documents/user/slices/365-slice.overview-command.md:517-519"
  - id: F006
    severity: concern
    category: under-specification
    summary: "D10 gives no rule for finding a parent architecture's open questions, so adopted projects can lose them silently"
    location: "project-documents/user/slices/365-slice.overview-command.md:285"
  - id: F007
    severity: concern
    category: under-specification
    summary: "D10 does not state how the `retroactive` mark or the dropped, deferred and deprecated marks are written"
    location: "project-documents/user/slices/365-slice.overview-command.md:287-291"
  - id: F008
    severity: concern
    category: alignment
    summary: "The Roadmap lists initiatives one by one, but the architecture asks for sequenced themes"
    location: "project-documents/user/slices/365-slice.overview-command.md:162"
  - id: F009
    severity: concern
    category: proportionality
    summary: "The design is several times the size its slice needs"
    location: "project-documents/user/slices/365-slice.overview-command.md"
  - id: F010
    severity: note
    category: walkthrough
    summary: "Walkthrough step 6 says Squadron has no concept, but an archived one exists"
    location: "project-documents/user/slices/365-slice.overview-command.md:494"
  - id: F011
    severity: note
    category: alignment
    summary: "An optional concept that cannot be read stops the run; the architecture says optional inputs degrade"
    location: "project-documents/user/slices/365-slice.overview-command.md:193-194"
  - id: F012
    severity: note
    category: error-handling
    summary: "No stop message for an unreadable slice plan"
    location: "project-documents/user/slices/365-slice.overview-command.md:187-190"
  - id: F013
    severity: note
    category: walkthrough
    summary: "Steps 3 and 4 describe their fixtures only in prose"
    location: "project-documents/user/slices/365-slice.overview-command.md:445-461"
  - id: F014
    severity: note
    category: walkthrough
    summary: "Walkthrough tool list, prerequisites and one expected message"
    location: "project-documents/user/slices/365-slice.overview-command.md:413-416"
  - id: F015
    severity: note
    category: integration
    summary: "The README sentence must sit under `## What Squadron does`"
    location: "project-documents/user/slices/365-slice.overview-command.md:97"
  - id: F016
    severity: pass
    category: alignment
    summary: "Scope and status claims match the plan and the repository"
    location: "project-documents/user/slices/365-slice.overview-command.md:61-63"
  - id: F017
    severity: pass
    category: consistency
    summary: "Both capability sentences are under the 100-character limit"
    location: "project-documents/user/slices/365-slice.overview-command.md:345-346"
---

# Review: slice — slice 365

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] D9 puts frontmatter above the `does` sentence, which the capability checker rejects

D9 says "The flag also needs frontmatter at the top of `overview.md`, where the capability test expects the `does` sentence." D2 (lines 138-140) says the first line of `overview.md` is the `does` sentence. Both cannot hold. `tests/docs/capability_texts.py:59-62` takes the first non-blank line of each command file and requires the sentence on it, so frontmatter above it fails `test_every_text_carries_its_sentences`. The existing command files (`commands/sq/review.md`, `commands/sq/onboard.md`) have no frontmatter. D9 itself decides the flag is not set, so no frontmatter is needed. Fix: delete the frontmatter sentence and state that `overview.md` has no frontmatter.

### [CONCERN] D8's "no other difference" rule conflicts with the Codex ban on argument substitution

D8 (lines 250-253) requires the two files to match from the first `##` on, except `$sq-overview` read as `/sq:overview`. The Claude command takes its input through `$ARGUMENTS`, as `commands/sq/onboard.md:7` does, and the Test Case at line 549 needs that input. Codex skills may not contain `$ARGUMENTS`, `$1` or `$2` (`test_no_agents_skill_uses_claude_argument_substitution`). The rule is documented at `tests/cli/test_install_commands.py:473-474`: the twins are "authored separately by necessity". The existing pair already differs: `commands/agents/sq-onboard/SKILL.md:12-13` says "The text the user typed after `$sq-onboard`", and its handoff step differs from the command's (SKILL.md:51 against onboard.md:36). So D8's pytest fails on its first run as written. Fix: either name the one allowed substitution in D8, or write the command so it needs no placeholder. I did not verify that Claude Code appends typed text to a command without `$ARGUMENTS`, so check that before choosing the second option. The line "D8 shows that it holds the same instruction" (line 572) changes with the choice.

### [CONCERN] Slice 361 is consumed but not declared

The frontmatter says `dependencies: [440]` (line 6), and Prerequisites says "None in this initiative" (line 76). The body consumes 480 (line 371) and 361 (line 372). D8's test (line 255) reads the gap-marker line from `commands/analysis/understand.md:276`, which 361 ships. If 361 changes that marker, this slice's pytest fails with no declared link. The slice plan keeps the link soft: "Reuses the provenance and gap-marker conventions from 361 if built after it; defines them itself if built first" (`project-documents/user/architecture/360-slices.document-intelligence.md:262-264`). The design can keep its copy, but it must declare the dependency: add 361 and 480 to the frontmatter and to Prerequisites, and say what happens if the marker moves.

### [CONCERN] Walkthrough step 5 needs a sibling repository and an unexplained route to the adopt step

Step 5 copies planning documents from `$repo/../tank-game-onboard` (line 477), a project outside this repository. A clean-start operator cannot run it. The last paragraph (lines 490-491) also asks for "a scratch copy at the adopt step" without saying how to reach that step. `sq onboard` reports `adopt` only when a comprehension document and a concept exist (`src/squadron/onboard/steps.py:88`). Fix: commit a small adopted fixture under `tests/`, or name the external path as a precondition with the message to print when it is missing, and state how the scratch copy reaches `adopt`.

### [CONCERN] Step 6's copy check skips validation silently after a killed run, and leaves the copy in the repository

`[ ! -e "$copy" ] && cp ... && { cf validate frontmatter "$copy"; rm "$copy"; }` leaves a stale copy if the run is killed between `cp` and `rm`. The next run's `[ ! -e ]` is then false, so the whole chain is skipped with no output and no validation, and the stray file remains in `project-documents/user/analysis/`. That breaks the "`git status` does not list the copy" check at line 522. The design names no undo for this state. Fix: remove the copy with a trap on exit, and print "copy already exists" instead of skipping silently.

### [CONCERN] D10 gives no rule for finding a parent architecture's open questions, so adopted projects can lose them silently

Row 285, and the bullet at lines 294-296, say Risks and Open Questions takes "the open questions its parent architecture states". D3's heading key-word rule (lines 167-170) covers only the concept's headings. No architecture heading is named. Squadron's own `project-documents/user/architecture/440-arch.brownfield-adoption.md` has no open-questions heading; its `##` headings are Overview, Design Goals, Architectural Principles, Current State, Envisioned State, Technical Considerations, Anticipated Slices, Non-Goals and Related Work. Without a rule, a model may find nothing and write a marker or nothing. Fix: add "Open Questions" to the key words in D3, and add a Test Case line: an architecture with no open-questions heading gives a marker under Risks and Open Questions.

### [CONCERN] D10 does not state how the `retroactive` mark or the dropped, deferred and deprecated marks are written

The rules depend on marks the command must recognize: `retroactive` (lines 288-289) and "marked dropped, deferred or deprecated" (line 291). The guide defines the retroactive form as a backticked `retroactive` token after the entry title, and says "a bare 'retroactive' is ordinary prose" (`project-documents/ai-project-guide/project-guides/guide.ai-project.brownfield-adoption.md:54-60`). The design names neither form. The dropped mark is common in squadron's own plans, and ticked: `project-documents/user/architecture/380-slices.pull-request-workflow.md:281` and `:359` read `[x] ... ⏪ Dropped 20261228`, and `420-slices.model-benchmark.md:166`, `:170` and `:199` do the same. So "a ticked slice is done" (line 287) is wrong for those entries unless the mark is read. Walkthrough step 5 and the Test Case at line 545 depend on this. Fix: name the forms the command reads.

### [CONCERN] The Roadmap lists initiatives one by one, but the architecture asks for sequenced themes

The architecture's field schema says the Roadmap is "Sequenced themes with dependency-driven ordering, no indices" (`project-documents/user/architecture/360-arch.document-intelligence.md:323`). The D3 Roadmap row lists initiatives in dependency order. Only D10 (line 293) groups slices into themes. In squadron's own document that puts internal initiative titles in front of a client one by one. Fix: group the initiative Roadmap into a few themes, using the same rule as D10. This does not change scope, so no `conflicts-with` tag.

### [CONCERN] The design is several times the size its slice needs

The 365 entry in the slice plan (`360-slices.document-intelligence.md:217-265`) is about fifty lines. The design is about 570 and assigns one command file with its twin, one capability entry, a README section, a changelog bullet, one onboard sentence, four status edits and tests. Cuts that keep every required behaviour:
- Component Structure (lines 89-103) and Technical Scope → Included (lines 50-63) list the same files. Keep one.
- Interfaces Required (lines 79-85) and Integration Points → Consumes (lines 368-372) restate each other.
- The D10 table (lines 278-285) repeats D3's rows. List only the rows that change.
- Data Flow (lines 107-116) repeats the stops in D4 (lines 184-200).
- Value (lines 41-46) restates the slice plan's Value (`360-slices.document-intelligence.md:247-248`).
- Success Criteria (lines 378-389) repeat walkthrough steps 2, 3 and 4 line for line. Keep one.
- D9 (lines 265-267) reduces to one line, given finding 1.
- Edge-case prose that a Test Case already covers: "Empty means absent" (lines 165-166) is Test Case line 538, and the dropped rule (line 291) is line 545. The concept-under-another-name rule (lines 196-198) has no Test Case line and should move there.

### [NOTE] Walkthrough step 6 says Squadron has no concept, but an archived one exists

The command reads only `project-guides/000-concept.{project}.md`, so the statement is true for the read path. `project-documents/user/archive/000-concept.squadron.md` does exist. Say "no concept in `project-guides/`" so an operator does not add one to pass the check.

### [NOTE] An optional concept that cannot be read stops the run; the architecture says optional inputs degrade

The architecture says the concept is optional, and "when absent, the skill degrades gracefully ... rather than failing" (`360-arch.document-intelligence.md:293-295`). D4 makes an unreadable concept a stop. Absent and unreadable differ, and the stated reason is sound. The architecture does not say so, so either note the reason in the architecture's amendment or accept the departure.

### [NOTE] No stop message for an unreadable slice plan

Data Flow step 1 stops when a slice plan is unreadable (line 110). D4 names an unreadable initiative plan (lines 187-190) but gives no message for a slice plan. This is rare, so it is a note. Fix: one sentence in D4 and one Test Case line.

### [NOTE] Steps 3 and 4 describe their fixtures only in prose

The thin and full fixtures are given as descriptions (lines 445-448 and 459-461), not as file content. Expected results such as "The count is 0" depend on the exact text. Name the files, or commit them under `tests/fixtures/`, so two runs use the same input.

### [NOTE] Walkthrough tool list, prerequisites and one expected message

(a) `--allowedTools "Read,Glob,Grep,Write,Bash(ls:*)"` grants no `mkdir`, but the command creates `analysis/` when it is missing (lines 316-317), and the scratch projects in steps 1 to 4 have no `analysis/`. Whether Claude Code's Write creates missing parent directories is unverified here. If it does not, step 3 stops. (b) The steps need `jq`, the `claude` CLI, `cf`, `shasum` and `uv` on the path, and none is listed. (c) Step 2's expected message at line 443 says "No such file or directory", but zsh prints "no matches found" before `ls` runs.

### [NOTE] The README sentence must sit under `## What Squadron does`

`check_readme` in `tests/docs/capability_texts.py` (line 102 defines the heading) looks for every `does` sentence inside `## What Squadron does` (README.md:12). The design says only "the entry's `does` sentence". Name the section so the sentence is not added under another heading.

### [PASS] Scope and status claims match the plan and the repository

The included items match the 365 entry in the slice plan (`360-slices.document-intelligence.md:217-265`), and the excluded items match its Future Work 1 (lines 331-334). Initiatives 380, 400, 420 and 440 are `[x]` with `Status: not_started` in `001-initiative-plan.squadron.md` (lines 35, 37, 39 and 41), and their slice plans are `status: complete`. Skill Pack Infrastructure (line 31) has no `Status:`, as step 6 says. The wheel force-includes `commands/` as a directory (`pyproject.toml:76`), so the new files ship without a change. The `--local`, `--receipts-dir` and `--ide` flags the walkthrough uses exist in `src/squadron/cli/commands/install.py`.

### [PASS] Both capability sentences are under the 100-character limit

The `does` sentence and the `use_when` sentence are each 97 characters. The limit is `MAX_SENTENCE_LENGTH = 100` (`tests/test_capabilities.py:120`). The name `describe-project` belongs directly after `onboard-project` in `_EXPECTED_NAMES`, as the design says.

### Run Digest

- Response length: 21774 chars
- Response is newline-free: no
- Tool calls made: 58
- Tool calls failed: 1
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 59
- Tokens — prompt / cached / cache write / completion / reasoning: 2583084 / 2355826 / 227224 / 142101 / not computed
- Duration: 583.2 s
- Cost: $0.61 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 17
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 17
- Finding-shaped matches — surviving validation: 17

## Resolution

- [concern] Finding 1, frontmatter and the `does` sentence: reworded. The sentence gave a reason not to set the flag; D9 now says `overview.md` has no frontmatter.
- [concern] Finding 2, twin equality and `$ARGUMENTS`: changed. The command takes no arguments, so D8 says neither file has the placeholder.
- [concern] Finding 3, dependencies: changed. 361 and 480 are declared, with what happens if the marker moves.
- [concern] Finding 4, step 5: changed. The sibling checkout is a stated precondition with a message. The live onboarding check is dropped; the test of D11 covers the sentence.
- [concern] Finding 5, the copy check: changed. A trap removes the copy, and an existing one is reported.
- [concern] Finding 6, open questions: changed. The heading is named in D3 and D10, and a test case covers its absence.
- [concern] Finding 7, how the marks are written: changed. D10 gives both forms.
- [concern] Finding 8, Roadmap themes: changed. D3 now says so.
- [concern] Finding 9, size: changed in part. The Data Flow diagram and the second list of consumed slices are cut. The rest is kept: the walkthrough and criteria are what Phase 6 checks against.
- [note] Findings 10, 12, 14 and 15: changed.
- [note] Finding 11, an unreadable concept stops: no change. D4 gives the reason.
- [note] Finding 13, fixtures in prose: left to the task breakdown, as the P4 run already noted.
