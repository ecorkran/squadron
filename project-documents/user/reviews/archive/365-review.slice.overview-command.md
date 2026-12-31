---
docType: review
layer: project
reviewType: slice
slice: overview-command
projectRules: [general.md]
project: squadron
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/365-slice.overview-command.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261231
dateUpdated: 20261231
reviewedSha: eff06dbf52308afcafb964364509150507e12b92
reviewedBlob: 499bd4928fb07d38d966031ef57249d88685390b
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/slices/365-slice.overview-command.md"
    chars: 21713
    sha256: 4c5e80e5ceecdf5bf60c812691afdcad179ec642305f8dd6e92f9e46a8c9fe8f
    whole: true
  - key: against
    path: "project-documents/user/architecture/360-arch.document-intelligence.md"
    chars: 31074
    sha256: 4c4496a78d4c7bb133cd670c6ec7e3fa5601b2bff1a8ad5473e1e1f184310611
    whole: true
filesRead:
  - "src/squadron/data/capabilities.toml"
  - "tests/test_capabilities.py"
  - "tests/docs/test_agent_overview_page.py"
  - "tests/cli/test_install_commands.py"
  - "commands/analysis/understand.md"
  - "commands/agents/sq-onboard/SKILL.md"
  - "commands/sq/onboard.md"
  - "tests/docs/test_capability_texts.py"
  - "src/squadron/skills/targets.py"
  - "src/squadron/documents/schema.py"
  - "src/squadron/cli/commands/install.py"
  - "project-documents/user/project-guides/001-initiative-plan.squadron.md"
  - "tests/docs/capability_texts.py"
  - "tests/cli/test_command_gate_text.py"
  - "tests/cli/test_command_surface.py"
  - "commands/sq/analysis.md"
  - "project-documents/ai-project-guide/project-guides/guide.ai-project.001-initiative-plan.md"
  - "project-documents/user/architecture/360-slices.document-intelligence.md"
  - "src/squadron/mcp_server/instructions.py"
  - "README.md"
  - "tests/cli/test_onboard_surfaces.py"
  - "src/squadron/cli/commands/overview.py"
searches:
  - "list_files commands/**/*.md in /Users/manta/source/repos/manta/squadron"
  - "grep onboard-project|sq-onboard|sq:onboard in /Users/manta/source/repos/manta/squadron"
  - "grep onboard-project|sq-onboard|sq:onboard|onboard\\.md in /Users/manta/source/repos/manta/squadron"
  - "list_files tests/**/test_capability*.py in /Users/manta/source/repos/manta/squadron"
  - "grep bundle_subdirs|opt-in|opt in|DELIVERIES|def resolve_root in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep topic|model|class AnalysisFrontmatter|DocumentStatus|docType in /Users/manta/source/repos/manta/squadron/src/squadron/documents/schema.py"
  - "grep --local|--receipts-dir|def install_commands|copies|receipt in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/install.py"
  - "list_files project-documents/user/{project-guides,analysis}/* in /Users/manta/source/repos/manta/squadron"
  - "list_files .understand-anything/** in /Users/manta/source/repos/manta/squadron"
  - "grep ^#{1,4} |Status|^project:|Indices are tentative|Non-goal|Non-Goal|[Oo]pen [Qq]uestion|[Dd]ependenc|dropped|Skill Pack Infrastructure in /Users/manta/source/repos/manta/squadron/project-documents/user/project-guides/001-initiative-plan.squadron.md"
  - "grep understand|trash in /Users/manta/source/repos/manta/squadron/.gitignore"
  - "grep 365|emphasis|Emphasis|Future Work|overview|Overview in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/360-slices.document-intelligence.md"
  - "grep COMMANDS\\.md|What Squadron does|Setting up a project|capabilit|instructions|OVERVIEW_PAGE|overview in /Users/manta/source/repos/manta/squadron"
  - "grep instructions|INTRODUCED|capabilit|describe|len\\(|== \\[|onboard in /Users/manta/source/repos/manta/squadron/tests/mcp_server"
  - "grep ^#{1,4} |^Set up a project|^- \\*\\*Set up in /Users/manta/source/repos/manta/squadron/README.md"
  - "grep ^#{1,4} |^\\| `?/sq:onboard|### .*onboard|^### /sq in /Users/manta/source/repos/manta/squadron/docs/COMMANDS.md"
  - "list_files project-documents/ai-project-guide/project-guides/**/*{000-concept,001-initiative-plan,process}* in /Users/manta/source/repos/manta/squadron"
  - "grep ^#{2,4} |Phase 1|Phase 0 in /Users/manta/source/repos/manta/squadron/project-documents/ai-project-guide/project-guides/guide.ai-project.000-concept.md"
  - "grep Phase 1|initiative plan|Initiative Plan in /Users/manta/source/repos/manta/squadron/project-documents/ai-project-guide/project-guides"
  - "grep \"sq-review\"|\"review\\.md\"|\"monitor\\.md\"|== 1[0-9]\\b|== 2[0-9]\\b|len\\(bundled|len\\(_agents|EXPECTED_SKILLS|EXPECTED_COMMANDS|\\[\"review\", \"monitor\" in /Users/manta/source/repos/manta/squadron/tests"
  - "grep [Oo]verview|sq overview|AGENT-OVERVIEW in /Users/manta/source/repos/manta/squadron/docs/AGENT-OVERVIEW.md"
  - "list_files project-documents/user/{slices,architecture}/{380,400,420,440}-*.md in /Users/manta/source/repos/manta/squadron"
  - "grep ^status: |^\\*\\*Status|^status: in /Users/manta/source/repos/manta/squadron/project-documents/user/slices"
  - "grep pyright in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep ^status:|^\\s*- \\[ \\]|^\\s*\\d+\\. \\[ \\] in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture"
  - "grep [Cc]heck off|checked off|box in /Users/manta/source/repos/manta/squadron/project-documents/ai-project-guide/project-guides/guide.ai-project.001-initiative-plan.md"
  - "grep README in /Users/manta/source/repos/manta/squadron/tests"
  - "grep understand-anything/knowledge-graph in /Users/manta/source/repos/manta/squadron/.git/index"
  - "grep ^## |^###  in /Users/manta/source/repos/manta/squadron/docs/AGENT-OVERVIEW.md"
  - "grep ^## \\[?[Uu]nreleased|^## \\[?0\\.26 in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "list_files tests/{skills,docs,mcp_server} in /Users/manta/source/repos/manta/squadron"
  - "grep ^\\[project\\.scripts\\]|^sq = |^squadron =  in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep Installed|--local|receipts in /Users/manta/source/repos/manta/squadron/README.md"
  - "list_files tests/skills/*.py in /Users/manta/source/repos/manta/squadron"
  - "grep disable-model-invocation in /Users/manta/source/repos/manta/squadron/commands"
  - "grep disable-model-invocation|auto-invoke|Does not auto-invoke in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/360-slices.document-intelligence.md"
  - "list_files commands/**/*.md in ."
  - "list_files tests/**/test_capability_texts.py in ."
  - "list_files project-documents/**/*initiative-plan*.md in ."
  - "list_files project-documents/**/*000-concept*.md in ."
  - "list_files project-documents/user/**/* in ."
  - "list_files project-documents/user/architecture/360-slices* in ."
  - "list_files project-documents/user/analysis/* in ."
  - "list_files project-documents/user/project-guides/* in ."
  - "grep ^\\*\\*Status|^Status:|^\\s*-?\\s*\\[[ xX]\\].*(380|400|420|440)|^#+ .*(380|400|420|440)|Skill Pack Infrastructure|Indices are tentative in /Users/manta/source/repos/manta/squadron/project-documents/user/project-guides/001-initiative-plan.squadron.md"
  - "list_files project-documents/user/architecture/{380,400,420,440}-* in ."
  - "grep def (create|show)_?pr|\\\"pr\\\"|add_typer\\(.*pr|def .*measure|metrology|static_snapshot|quality in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "grep ^status:|^\\s*\\d*\\.?\\s*\\[ \\]|^\\s*-?\\s*\\[ \\] in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture"
  - "list_files src/squadron/cli/commands/*.py in ."
  - "list_files src/squadron/{metrology,benchmark,skills,documents}/**/*.py in ."
  - "grep ^#{1,3} |sq overview|onboard-project|/sq:onboard|sq onboard in /Users/manta/source/repos/manta/squadron/README.md"
  - "grep ^#{1,3} |onboard|sq overview|/sq: in /Users/manta/source/repos/manta/squadron/docs/AGENT-OVERVIEW.md"
  - "grep analysis|DocumentStatus|topic|model|deferred|deprecated in /Users/manta/source/repos/manta/squadron/src/squadron/documents/schema.py"
  - "grep overview|sq --help|instructions in /Users/manta/source/repos/manta/squadron/src/squadron"
  - "list_files tests/**/*overview*.py in ."
  - "grep instructions|capabilit|len\\(|count|== \\d+ in /Users/manta/source/repos/manta/squadron/tests/mcp_server"
  - "grep onboard\\.md|sq-onboard|sq:onboard|\\$sq-|len\\(EXPECTED|len\\(_agents|EXPECTED_FILES|agents_skill_names|== 11|== 10|== 9\\b in /Users/manta/source/repos/manta/squadron/tests"
  - "grep sq:|sq-[a-z]+ in /Users/manta/source/repos/manta/squadron/tests/docs"
  - "grep bundle_subdirs|layout\\(|def get_commands_source|receipt_name\\( in /Users/manta/source/repos/manta/squadron/src/squadron/cli/commands/install.py"
  - "grep ^#{1,4} |INFERRED|GAP in /Users/manta/source/repos/manta/squadron/project-documents/ai-project-guide/project-guides/guide.ai-project.000-concept.md"
  - "list_files {CHANGELOG.md,tests/skills/*.py,tests/cli/test_overview.py} in ."
  - "grep /sq:(summary|stats|pr|monitor)|sq:review in /Users/manta/source/repos/manta/squadron/docs"
  - "grep install-commands|sq install|Unreleased|^##  in /Users/manta/source/repos/manta/squadron/CHANGELOG.md"
  - "list_files {.understand-anything/knowledge-graph.json,.understand-anything/meta.json,project-documents/user/slices/204-*.md,project-documents/user/architecture/180-*.md} in ."
  - "grep reopen|Reopen|slice 204|204 in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture"
  - "grep ^status:|^dateUpdated: in /Users/manta/source/repos/manta/squadron/project-documents/user/slices/204-slice.merge-only-code-that-was-reviewed-and-checked.md"
  - "grep ^status: in /Users/manta/source/repos/manta/squadron/project-documents/user/architecture/180-slices.pipeline-intelligence.md"
turns: 106
promptTokens: 5999191
cachedTokens: 5489685
cacheWriteTokens: 509438
completionTokens: 283239
durationSeconds: 1169.9
costUsd: 1.250418
runId: run-20261231-p4-6b3ae0ce
squadronVersion: 0.26.15
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "D1's reason is wrong: the analysis pack installs by default"
    location: "src/squadron/skills/targets.py:172"
  - id: F002
    severity: concern
    category: integration
    summary: "The catalog fixes the first line and the Codex description, and D2 does not say so"
    location: "src/squadron/data/capabilities.toml:3-7"
  - id: F003
    severity: concern
    category: correctness
    summary: "\"Solution or Approach\" matches Development Approach"
    location: "project-documents/user/slices/365-slice.overview-command.md:161-164"
  - id: F004
    severity: concern
    category: integration
    summary: "The page test the new entry triggers is missing from the component table"
    location: "tests/docs/test_agent_overview_page.py:45-49"
  - id: F005
    severity: concern
    category: under-specification
    summary: "\"Unfinished\" is undefined for Roadmap, and the checkbox reading is wrong"
    location: "project-documents/user/slices/365-slice.overview-command.md:156"
  - id: F006
    severity: concern
    category: correctness
    summary: "Risks would take process history from the plan's Notes"
    location: "project-documents/user/slices/365-slice.overview-command.md:157"
  - id: F007
    severity: concern
    category: under-specification
    summary: "Nothing decides whether an agent may start the command, though it writes a file"
    location: "project-documents/user/slices/365-slice.overview-command.md:111"
  - id: F008
    severity: concern
    category: architecture
    summary: "The staleness line is dropped, against the architecture's provenance rule and the 361 shape the design says it repeats"
    location: "project-documents/user/slices/365-slice.overview-command.md:274-275"
  - id: F009
    severity: concern
    category: error-handling
    summary: "\"Never overwrites\" has no mechanism behind it"
    location: "project-documents/user/slices/365-slice.overview-command.md:252-254"
  - id: F010
    severity: concern
    category: error-handling
    summary: "Failure paths for reading the concept and writing the file are not handled"
    location: "project-documents/user/slices/365-slice.overview-command.md:186-189"
  - id: F011
    severity: concern
    category: verification
    summary: "The walkthrough leaves a generated document in the repo with no owner"
    location: "project-documents/user/slices/365-slice.overview-command.md:422-428"
  - id: F012
    severity: concern
    category: proportionality
    summary: "Proportionality: scaffolding and history to cut"
    location: "project-documents/user/slices/365-slice.overview-command.md:340-440"
  - id: F013
    severity: concern
    category: test-design
    summary: "The Claude/Codex identity test needs whitespace normalisation, and \"as sq-onboard does\" is not an identity precedent"
    location: "project-documents/user/slices/365-slice.overview-command.md:240-241"
  - id: F014
    severity: concern
    category: operator-path
    summary: "An existing installation is never walked, and the upgrade step is missing from the design and the CHANGELOG bullet"
    location: "project-documents/user/slices/365-slice.overview-command.md:56"
  - id: F015
    severity: concern
    category: consistency-with-plan
    summary: "The provenance block is exempt from the no-internal-vocabulary check, and it writes a raw status value"
    location: "project-documents/user/slices/365-slice.overview-command.md:323-324"
  - id: F016
    severity: concern
    category: proportionality
    summary: "Proportionality: D8 is restated three times, and an edge case gets its own section"
    location: "project-documents/user/slices/365-slice.overview-command.md:298-301"
  - id: F017
    severity: note
    category: uncategorized
    summary: "Six fields come from the plan, not five"
    location: "project-documents/user/slices/365-slice.overview-command.md:182-183"
  - id: F018
    severity: note
    category: uncategorized
    summary: "The document's place for deferred initiatives is not stated"
    location: "project-documents/user/slices/365-slice.overview-command.md:203"
  - id: F019
    severity: note
    category: uncategorized
    summary: "The target status for the four edits is not stated"
    location: "project-documents/user/slices/365-slice.overview-command.md:59-61"
  - id: F020
    severity: note
    category: uncategorized
    summary: "Detecting a concept under another name is unspecified"
    location: "project-documents/user/slices/365-slice.overview-command.md:185-187"
  - id: F021
    severity: note
    category: uncategorized
    summary: "The project name falls back to the file name silently"
    location: "project-documents/user/slices/365-slice.overview-command.md:185-187"
  - id: F022
    severity: note
    category: uncategorized
    summary: "The model id rule omits the \"unknown\" disclosure"
    location: "project-documents/user/slices/365-slice.overview-command.md:256-258"
  - id: F023
    severity: note
    category: uncategorized
    summary: "The MCP and `sq` subcommand exclusions have no reason"
    location: "project-documents/user/slices/365-slice.overview-command.md:65-66"
  - id: F024
    severity: note
    category: uncategorized
    summary: "The README section sits under \"Skill packs\""
    location: "project-documents/user/slices/365-slice.overview-command.md:292-296"
  - id: F025
    severity: note
    category: uncategorized
    summary: "The sq-onboard precedent is loose"
    location: "project-documents/user/slices/365-slice.overview-command.md:121-122"
  - id: F026
    severity: note
    category: uncategorized
    summary: "Test Cases omit several decided behaviours"
    location: "project-documents/user/slices/365-slice.overview-command.md:442-456"
  - id: F027
    severity: note
    category: uncategorized
    summary: "The existing-installation path is not walked"
    location: "project-documents/user/slices/365-slice.overview-command.md:346-361"
  - id: F028
    severity: note
    category: uncategorized
    summary: "Walkthrough fixtures for steps 3 and 4 are prose only"
    location: "project-documents/user/slices/365-slice.overview-command.md:374-376"
  - id: F029
    severity: note
    category: under-specification
    summary: "Index uniqueness across topics is undefined, and the no-overwrite promise has no mechanism"
    location: "project-documents/user/slices/365-slice.overview-command.md:252-254"
  - id: F030
    severity: note
    category: parent-alignment
    summary: "Staleness line dropped; 360 says every generated document records it"
    location: "project-documents/user/slices/365-slice.overview-command.md:274-275"
  - id: F031
    severity: note
    category: parent-alignment
    summary: "The field heading differs from 360"
    location: "project-documents/user/slices/365-slice.overview-command.md:157"
  - id: F032
    severity: note
    category: under-specification
    summary: "The \"run it and stop\" branch in D2 cannot be reached as written"
    location: "project-documents/user/slices/365-slice.overview-command.md:135-136"
  - id: F033
    severity: note
    category: under-specification
    summary: "Roadmap placement of an initiative with no `Status:` is unstated"
    location: "project-documents/user/slices/365-slice.overview-command.md:156"
  - id: F034
    severity: note
    category: error-handling
    summary: "Two failure modes have no stated handling"
    location: "project-documents/user/slices/365-slice.overview-command.md:108"
  - id: F035
    severity: note
    category: honesty
    summary: "\"complete (reopened …)\" drops a qualifier that can mislead"
    location: "project-documents/user/slices/365-slice.overview-command.md:207-209"
  - id: F036
    severity: note
    category: consistency
    summary: "Walkthrough step 4 says six initiatives where its own list has seven"
    location: "project-documents/user/slices/365-slice.overview-command.md:388-389"
  - id: F037
    severity: note
    category: state
    summary: "The walkthrough leaves a generated sample in the repository with no keep-or-remove decision"
    location: "project-documents/user/slices/365-slice.overview-command.md:422-428"
  - id: F038
    severity: note
    category: hidden-dependency
    summary: "The walkthrough depends on tools that Dependencies does not list"
    location: "project-documents/user/slices/365-slice.overview-command.md:70-82"
  - id: F039
    severity: note
    category: wording
    summary: "The `does` sentence says \"for clients and managers\" and implies the concept is required"
    location: "project-documents/user/slices/365-slice.overview-command.md:282"
  - id: F040
    severity: note
    category: placement
    summary: "The README section would sit under \"Skill packs\""
    location: "project-documents/user/slices/365-slice.overview-command.md:294"
  - id: F041
    severity: note
    category: edge-case
    summary: "A concept in `user/archive/` is not addressed"
    location: "project-documents/user/slices/365-slice.overview-command.md:185-187"
  - id: F042
    severity: pass
    category: uncategorized
    summary: "The four status corrections match squadron's plan and slice plans"
    location: "project-documents/user/slices/365-slice.overview-command.md:59-61"
  - id: F043
    severity: pass
    category: uncategorized
    summary: "The D5 status vocabulary matches the initiative-plan guide"
    location: "project-documents/user/slices/365-slice.overview-command.md:198-205"
  - id: F044
    severity: pass
    category: uncategorized
    summary: "The gap-marker syntax matches understand.md"
    location: "project-documents/user/slices/365-slice.overview-command.md:169-175"
  - id: F045
    severity: pass
    category: uncategorized
    summary: "The sentence lengths and the page limit are as stated"
    location: "project-documents/user/slices/365-slice.overview-command.md:282-290"
---

# Review: slice — slice 365

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 24 findings | $0.6385 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 25 findings | $0.6090 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 20 → 16 findings | $0.0029 |

## Findings

### [CONCERN] D1's reason is wrong: the analysis pack installs by default

D1 (`project-documents/user/slices/365-slice.overview-command.md:118-120`) says `commands/analysis/understand.md` "comes with the opt-in analysis pack, so for many users the reference would lead nowhere." The code contradicts this. The Claude target's `bundle_subdirs` is `("sq", "analysis")`, `install.py:147-154` installs every claimed subdirectory with no opt-in, and `tests/cli/test_install_commands.py:220-235` asserts a plain install writes `analysis/` files. Every Claude user who runs `sq install-commands` gets `understand.md`. The self-contained decision can stand, but its reason must change. For example: a first-party command should not depend on another command's file, which a user can delete and whose markers the D8 test guards.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "D1's premise is wrong: `commands/analysis/understand.md` is installed by every Claude install" (project-documents/user/slices/365-slice.overview-command.md:118-120)

The design says the file "comes with the opt-in analysis pack, so for many users the reference would lead nowhere." `src/squadron/skills/targets.py:172` sets the Claude `bundle_subdirs` to `("sq", "analysis")`, and `src/squadron/cli/commands/install.py:147-154` writes every subdirectory the target claims. `tests/cli/test_install_commands.py:229-235` asserts that a default install writes `analysis/` files. So a plain `sq install-commands` puts `analysis/understand.md` into `~/.claude/commands/analysis/`. A Codex install is different: it writes only the agents tree (`targets.py:188`), so a Codex user does not get that file. Keeping the instruction self-contained is still right for Codex, but the stated reason and the rejected-fragment rationale must change.

### [CONCERN] The catalog fixes the first line and the Codex description, and D2 does not say so

`capabilities.toml` lines 3-7 say each `commands/sq/*.md` carries its `does` sentence as its first line, and each SKILL carries it in `description`. `tests/docs/capability_texts.py:48-63` checks the first non-blank line of the Claude file, and `:86-98` checks the parsed Codex `description`. `commands/sq/onboard.md:1` shows the pattern. The design instead says the first line "says whose overview it is" and the instruction "opens with" the `sq overview` note (lines 134-136), and the Codex twin is "the same instruction with Codex frontmatter" (line 91). Following the design fails `test_capability_texts.py`. Fix: state that line 1 of both files and the SKILL `description` are the `does` sentence verbatim, and move the D2 distinction into `does` or the paragraph after it. The Codex frontmatter also needs `name: sq-overview`, which `test_install_commands.py:535-545` checks against the directory name.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The catalog test requires the `does` sentence as the first line and in the Codex description; D2 specifies neither" (project-documents/user/slices/365-slice.overview-command.md:134)

`tests/docs/capability_texts.py:48-63` takes the first non-blank line of `commands/sq/<name>.md` and requires it to contain the capability's `does`. `:86-98` requires the Codex `SKILL.md` description to contain it too. `capabilities.toml:4-7` states the same rule, and `commands/sq/onboard.md:1` is the sentence. D2 says only that the first line "says whose overview it is", so it misses both requirements. The `does` text on line 282 ("Writes an overview of a project for clients and managers…") does not say whose project it is, yet D2's separation from `sq overview` has to rest on that sentence. Fix: state that line 1 of `overview.md` and the SKILL description are the `does` sentence, and settle its wording before the first commit.

### [CONCERN] "Solution or Approach" matches Development Approach

Read literally, "Solution or Approach" matches any heading containing "Approach", including `### Development Approach` (`guide.ai-project.000-concept.md:84`). The same paragraph says "Development Approach" never matches, so the rule contradicts itself. A concept whose Solution Approach is empty but whose Development Approach has text would put Development Approach content into the Approach field. The concept template always has both headings, so this is normal use. Fix: key the match on "Solution Approach" only, and add a Test Cases line: an empty Solution Approach with a filled Development Approach gives an Approach marker.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The heading key-word rule matches "Development Approach" and mis-sources Approach in normal use" (project-documents/user/slices/365-slice.overview-command.md:161-164)

The rule lists "Solution or Approach" as the key words, then says "Development Approach" "never match". A matcher that takes "Approach" as a key word matches both. The concept guide template has both headings, `### Solution Approach` (`guide.ai-project.000-concept.md:67`) and `### Development Approach` (:84), so this is the normal case. Development Approach holds the test-tree and CI observations, which would then appear as the project's approach. Fix: use "Solution" as the key word for Approach, and state that "Approach" alone never matches.

### [CONCERN] The page test the new entry triggers is missing from the component table

`test_every_capability_command_is_on_the_page` requires each capability's `commands`, here `/sq:overview`, to appear in `docs/AGENT-OVERVIEW.md`. The page lists commands as bullets (`docs/AGENT-OVERVIEW.md:48`). The design's table lists only the word limit for that file (line 97), and says only the entry's "sentences" go on the page (line 93). Following the table fails this test. Fix: add to lines 93 and 97 that the page carries a bullet naming `/sq:overview` after `/sq:onboard`.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The AGENT-OVERVIEW page needs the literal `/sq:overview`, which the design does not add" (project-documents/user/slices/365-slice.overview-command.md:93-97)

`tests/docs/test_agent_overview_page.py:45-49` requires every capability command, including `/sq:overview`, to appear on the page. The design changes the page only by adding "the entry's sentences" (line 93), and neither sentence contains the command name. As written, that existing test fails. Fix: add `/sq:overview` to the page's "When to use it" list beside `/sq:onboard` (page line 48), and include it in the word estimate.

### [CONCERN] "Unfinished" is undefined for Roadmap, and the checkbox reading is wrong

The Roadmap row takes "unfinished initiatives", but D5 says Status alone decides progress and the box is unreliable. Squadron's plan shows the problem: initiatives 100 (`001-initiative-plan.squadron.md:21`) and 140 (line 22) are ticked `[x]` with `Status: in_progress`. A box reading drops both from Roadmap while they are under way. Fix: define unfinished as Status `not_started` or `in_progress`, and say a missing Status is a marker, not unfinished.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Risks would take process history from the plan's Notes

The Risks source is "Plan, Notes and open questions in the entries." D3 excludes only the template line (167). Squadron's own Notes (`001-initiative-plan.squadron.md:73-76`) are history, such as "Initiative 140 supersedes the earlier ... draft" and the 2026-04-06 re-indexing. Those are neither risks nor open questions, and step 5 does not check the Risks content. Success criterion line 320 ("a complete plan and concept has no marker") holds only when the plan has an open question, and "complete" is undefined. Fix: define Risks as stated risks and open questions, exclude history and status notes, and add a Test Cases line for a plan whose Notes are history only (Risks marker).

Reviewer: haiku-xhigh, run 1

### [CONCERN] Nothing decides whether an agent may start the command, though it writes a file

Line 111 says "There is no confirmation step", but the design never says whether the model may run the command unprompted. The new `use_when` (line 283) tells agents to reach for it, so an agent could write a file into the user's repo mid-conversation. The repo's conventions differ: `commands/analysis/understand.md:3` says "Does not auto-invoke", and `commands/analysis/tech-debt-audit.md` sets `disable-model-invocation`. If the design sets that flag, `tests/cli/test_install_commands.py:558-574` then requires `commands/agents/sq-overview/agents/openai.yaml` with `allow_implicit_invocation: false`, which the Component Structure table (lines 90-91) omits. Fix: decide and state it. I recommend "Does not auto-invoke" plus the flag and the openai.yaml, because the run has a side effect.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The staleness line is dropped, against the architecture's provenance rule and the 361 shape the design says it repeats

The architecture's Provenance block section (360-arch, Capability 1) says every document from either capability carries a staleness state. `commands/analysis/understand.md:349-350` says slice 365 "reuses this same block shape". The design claims at line 312 to repeat 361's shape, then drops the staleness line because the inputs are "not a snapshot." The architecture's principle is "never skip silently." Fix: keep the line as "Staleness: not checked, no graph is read." This changes no contract.

Reviewer: haiku-xhigh, run 1

### [CONCERN] "Never overwrites" has no mechanism behind it

The index is "the lowest unused one," chosen by listing, and then the file is written with the Write tool, which replaces an existing file without asking. Two runs in one project, or a listing taken before another run wrote, can overwrite an overview. The claim is unenforced, and Test Case line 453 tests a state the rule does not prevent. Fix: the instruction re-checks the chosen path just before the Write and takes the next index if it exists, or writes with noclobber through Bash. Keep line 453 as the test of that behaviour.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Failure paths for reading the concept and writing the file are not handled

D4 ends "Everything else produces a document." It does not say what happens when the concept exists but cannot be read, so the document would be written with concept-sourced fields marked as gaps and no notice. It also does not say what the reply does when the write fails or the `analysis/` directory cannot be created (line 252 says it is created if missing). A reply that gives a path after a failed write names a file that does not exist. The criteria require an explicit strategy for each I/O path. Fix: an unreadable concept stops the run, naming its path; a failed write replies with the error and no path.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The walkthrough leaves a generated document in the repo with no owner

Step 5 copies the squadron sample into `project-documents/user/analysis/` with `cp -n`. Step 6's `rm -rf "$out"` removes only scratch. The file stays, the next squadron run takes index 947, and the design does not say whether it is kept or committed. Fix: after the `cf validate` line, `rm` the copied file, unless the design says the file is kept and committed as this slice's sample.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Proportionality: scaffolding and history to cut

- The 100-line walkthrough is marked at line 342 as a draft "to be replaced by the steps as run in Phase 6." Replace it with the step list. The Test Cases section (442-456) already names the same cases ("These are walkthrough cases").
- History: the "Revised 20261231 from the August design" paragraph (38-40) and D5's "The August design also read the checkbox" (194-196) narrate an earlier draft. Keep the decisions and drop the narration.
- D5's examples (207-209) repeat Test Cases lines 448-449.
- D2 restates the architecture's naming rationale ("The architecture settled this name..."). One sentence will do.
- "Arguments" (298-301) gives a whole section to a case that needs one line.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The Claude/Codex identity test needs whitespace normalisation, and "as sq-onboard does" is not an identity precedent

D8 requires the two files to be "identical" from the first `##` heading on. The repo's own test says twins can't be compared that way: `tests/cli/test_command_gate_text.py:29-31` collapses whitespace because "Twins wrap at different widths". `commands/sq/onboard.md` is unwrapped, while `commands/agents/sq-onboard/SKILL.md:17-18` wraps at about 100 columns, so a strict comparison fails on wrapping alone. The two onboard files also differ in content: `--ide agents` at SKILL.md:39-42, and `$understand` at SKILL.md:56 where onboard.md has `/understand`. So line 121 ("as `sq-onboard` does") describes a full-text twin, not an identical one. Fix: say that D8 compares with whitespace collapsed, and list the only permitted substitutions.

Reviewer: haiku-xhigh, run 2

### [CONCERN] An existing installation is never walked, and the upgrade step is missing from the design and the CHANGELOG bullet

Walkthrough step 1 (lines 346-361) installs into fresh scratch projects only. A user with squadron already installed gets `/sq:overview` only after `sq install-commands`, and `$sq-overview` only after `sq install-commands --ide codex`. The design says neither, and the CHANGELOG bullet on line 56 doesn't either. The 0.26.3 entry does exactly this for changed commands (`CHANGELOG.md:175`). Fix: the bullet names both commands, and step 1 adds one run against a project with a previous install. That run checks that the receipt lists `overview.md` and that unrelated files in `sq/` and `analysis/` survive. The mechanism is already covered by `tests/cli/test_install_commands.py:238-254`.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The provenance block is exempt from the no-internal-vocabulary check, and it writes a raw status value

The slice plan's criterion is "No slice index, phase number, initiative index, or frontmatter field appears in the body" (`project-documents/user/architecture/360-slices.document-intelligence.md:248`). The design narrows it to "From Purpose on" (lines 323-324). The provenance block is body prose (`commands/analysis/understand.md:321`). Line 271 writes `not_started` in the "Statuses to check" row, and D6 (lines 217-218) says raw status values go. Fix: write "planned" in that row, and run the vocabulary check over the whole body. Or state in the slice plan why provenance is exempt.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Proportionality: D8 is restated three times, and an edge case gets its own section

Name the cuts:
1. **Arguments (298-301)** handles one edge case. Move it to a Test Cases line: "typed text after the command: reply says it was not used; document written."
2. **D8** appears in the component table (line 94), in D8 prose (238-246) and as the last three Test Cases (454-456). Keep it in D8 and have the other two point to it.
3. **"Benefits has at most six themes"** (165-166) has no source in 360 or the slice plan. Drop it or cite its source.
4. **Data Flow (101-109)** restates the steps that Implementation Details (252-275) gives again. Keep one.

Reviewer: haiku-xhigh, run 2

### [NOTE] Six fields come from the plan, not five

Purpose also falls back to the plan (line 149), so six fields come from it: Purpose, Benefits, Scope, Status, Roadmap and Risks. Correct the count, or the list.

Reviewer: haiku-xhigh, run 1

### [NOTE] The document's place for deferred initiatives is not stated

D5 says a deferred initiative is "not in Roadmap" but does not say whether Status lists it. D3 puts deferred and dropped initiatives in Scope as excluded. State whether Status shows them, and how.

Reviewer: haiku-xhigh, run 1

### [NOTE] The target status for the four edits is not stated

The design corrects four `not_started` statuses without naming the value. Their slice plans are `status: complete` (`architecture/380-slices.pull-request-workflow.md:7`, `400-slices.code-quality-measurement.md:7`, `420-slices.model-benchmark.md:7`, `440-slices.brownfield-adoption.md:7`), so the value is `complete`. Say it at line 466.

Reviewer: haiku-xhigh, run 1

### [NOTE] Detecting a concept under another name is unspecified

"A concept under another name is not read, and the reply says so" needs the instruction to list `000-*` files in the project guides. Say how the name is found.

Reviewer: haiku-xhigh, run 1

### [NOTE] The project name falls back to the file name silently

The general rules say never to use silent fallback values. The name taken from the file name should appear in the provenance Source line, or the run should stop.

Reviewer: haiku-xhigh, run 1

### [NOTE] The model id rule omits the "unknown" disclosure

`understand.md:383-385` says to write `model: unknown` and to say so in the Generated by line, and `tests/cli/test_command_gate_text.py:157` pins that for understand. The design copies "a guessed id is never written" but not the disclosure. Copy the rule.

Reviewer: haiku-xhigh, run 1

### [NOTE] The MCP and `sq` subcommand exclusions have no reason

The squadron plan's 480 entry (`001-initiative-plan.squadron.md:43`) states an "interface-parity rule (CLI, slash commands and MCP produce identical results)." The architecture makes capability (b) a slash command, and that is the reason the design can exclude the other two surfaces. Say so, so the exclusion traces back.

Reviewer: haiku-xhigh, run 1

### [NOTE] The README section sits under "Skill packs"

In the README, `### Setting up a project` (line 410) falls under `## Skill packs (sq skills)` (line 380). "Directly after" places a first-party overview inside the pack section. Consider a top-level `##` section, for example before `## Exit codes` (line 424).

Reviewer: haiku-xhigh, run 1

### [NOTE] The sq-onboard precedent is loose

`commands/sq/onboard.md` is the 15-line loop, and `commands/agents/sq-onboard/SKILL.md` carries the steps, so the two are not copies. D8's identity test is new, not an existing pattern. Drop the precedent or state it accurately.

Reviewer: haiku-xhigh, run 1

### [NOTE] Test Cases omit several decided behaviours

Add one-line cases for: an unknown or missing `Status:` word gives a marker; Benefits capped at six; a typed argument is reported as unused; a plan with no `project:` field; a concept under another name is named in the reply; a plan with damaged frontmatter stops the run.

Reviewer: haiku-xhigh, run 1

### [NOTE] The existing-installation path is not walked

Step 1 installs only into fresh scratch projects with fresh receipts. The criteria call for walking from an existing installation. Add a step: install the previous bundle, install the new one over it, and check that `sq/overview.md` appears and the receipt lists it. The README section should also say that the command appears once `sq install-commands` is re-run.

Reviewer: haiku-xhigh, run 1

### [NOTE] Walkthrough fixtures for steps 3 and 4 are prose only

Step 2 gives the plan's exact text, but steps 3 and 4 describe the thin and full projects in prose, so the two runs cannot be repeated identically. Pin the files or add a fixture directory.

Reviewer: haiku-xhigh, run 1

### [NOTE] Index uniqueness across topics is undefined, and the no-overwrite promise has no mechanism

The Write tool replaces an existing file silently, and the design names no check before writing. "Lowest unused" does not say whether "unused" means the number or the exact file name. The analysis directory uses one number series across topics (940-942 tech-debt, 943-944 comprehension, 945 candidates), so the check should look at the number. Name the check in the instruction: list `user/analysis/{index}-*` and take the next number if any file matches. Test Case line 453 already gives the expected result.

Reviewer: haiku-xhigh, run 2

### [NOTE] Staleness line dropped; 360 says every generated document records it

`360-arch.document-intelligence.md:206-209` lists "Staleness state" in the provenance block that "every document generated by either capability carries". The design drops it for capability (b) with a reason 360 does not give. Write "Staleness: not applicable, no graph was read" so the omission is explicit.

Reviewer: haiku-xhigh, run 2

### [NOTE] The field heading differs from 360

`360-arch.document-intelligence.md:321` names the field "Risks / Open Questions". The design uses "Risks and Open Questions". Pick one.

Reviewer: haiku-xhigh, run 2

### [NOTE] The "run it and stop" branch in D2 cannot be reached as written

The instruction says: if the user wants squadron's own page, run `sq overview` and stop. But Arguments (298-301) says typed text is not used, so the branch can only be triggered by conversation context. Running `sq overview` also needs a Bash permission that the walkthrough's `--allowedTools` list omits (line 354 allows `Bash(ls:*)` only). State the trigger, or drop the branch and rely on the README sentence.

Reviewer: haiku-xhigh, run 2

### [NOTE] Roadmap placement of an initiative with no `Status:` is unstated

Roadmap uses "unfinished initiatives", but an initiative with no `Status:` gets a marker in Status (D5). Squadron's Skill Pack Infrastructure (`001-initiative-plan.squadron.md:31`) is such an initiative. Say whether it appears in Roadmap, and with what marker.

Reviewer: haiku-xhigh, run 2

### [NOTE] Two failure modes have no stated handling

D4 covers an unreadable plan and a concept under another name. It does not cover an unreadable `000-concept.{project}.md`, or a Write that fails. Neither loses data, so neither needs a stop. The reply must still not give a path for a file that was not written. Add one Test Case line for each: unreadable concept gives a marker and a provenance note; failed write gives an error and no path.

Reviewer: haiku-xhigh, run 2

### [NOTE] "complete (reopened …)" drops a qualifier that can mislead

The first-word rule (and test line 449) turns `complete (reopened 20261227 for slice 204)` into "Done". Squadron's initiative 180 has that text (`001-initiative-plan.squadron.md:23`), but slice 204 and 180's slice plan are both `status: complete` now, so squadron's output is accurate. For a project where reopened work is still open, the overview would overstate progress, which 360's "Status is honest" rule forbids. Consider surfacing "reopened" under Statuses to check.

Reviewer: haiku-xhigh, run 2

### [NOTE] Walkthrough step 4 says six initiatives where its own list has seven

"Six initiatives: one for each status of D5, and a ticked one that says `not_started`." D5 has five words and a missing-or-other case, which is six values, plus the ticked initiative: seven. Say seven, or say which two cases share one entry.

Reviewer: haiku-xhigh, run 2

### [NOTE] The walkthrough leaves a generated sample in the repository with no keep-or-remove decision

Step 5 copies the squadron-generated document into `project-documents/user/analysis/` so `cf validate` can check it. Nothing says whether it stays. If it stays, the next run's index moves on from 946, and it should be committed as the sample that Development Approach mentions. If not, remove it after validating. One sentence settles it.

Reviewer: haiku-xhigh, run 2

### [NOTE] The walkthrough depends on tools that Dependencies does not list

The Dependencies section lists only squadron slices. The walkthrough uses `claude` (352), `jq` (355, 407), `shasum` (392), `uv` (351) and `cf validate frontmatter` (427). Name them under Prerequisites so a run on a machine without them fails clearly. `cf` is external, though `understand.md` already relies on it.

Reviewer: haiku-xhigh, run 2

### [NOTE] The `does` sentence says "for clients and managers" and implies the concept is required

360 names client, management and colleague readings (`360-arch.document-intelligence.md:344-345`), and the concept is optional (`360-arch.document-intelligence.md:290`). The sentence goes into the README, the page and the command's first line, so an error here repeats in all three. Reword it within the 100-character limit to cover colleagues and to make the concept optional.

Reviewer: haiku-xhigh, run 2

### [NOTE] The README section would sit under "Skill packs"

"### Project overviews" is placed after "### Setting up a project", which is under "## Skill packs (`sq skills`)" (`README.md:380-410`). `360-arch.document-intelligence.md:408-411` says capability (b) is a first-party command, not a pack skill. Place it with the first-party command material, or accept the placement and say so.

Reviewer: haiku-xhigh, run 2

### [NOTE] A concept in `user/archive/` is not addressed

`project-documents/user/archive/000-concept.squadron.md` exists. The command reads only `project-guides/`, so "no concept" is correct for squadron's run. But D4's rule (a concept under another name is not read, and the reply says so) does not cover an archived concept of the right name. Decide whether the reply should mention it.

Reviewer: haiku-xhigh, run 2

### [PASS] The four status corrections match squadron's plan and slice plans

`001-initiative-plan.squadron.md:35, 37, 39, 41` show `Status: not_started` for 380, 400, 420 and 440. Their slice plans (`380-`, `400-`, `420-`, `440-slices…md`, line 7) are all `status: complete`. Code exists for each: `src/squadron/cli/commands/pr.py`, `src/squadron/metrology/snapshot/`, `src/squadron/benchmark/`, `src/squadron/cli/commands/onboard.py`. The slice plan (`360-slices…md:238-241`) assigns this correction to 365.

Reviewer: haiku-xhigh, run 2

### [PASS] The D5 status vocabulary matches the initiative-plan guide

The guide allows `not_started | in_progress | complete | deferred | deprecated` (`guide.ai-project.001-initiative-plan.md:97`). The table has the same five values plus the marker. The guide's Notes (line 72) say a ticked box means architecture and slice plans are complete, as D5 says.

Reviewer: haiku-xhigh, run 2

### [PASS] The gap-marker syntax matches understand.md

`[GAP: {what is missing} — {which input would supply it}]` is the line at `commands/analysis/understand.md:276`, and both halves are required there too.

Reviewer: haiku-xhigh, run 2

### [PASS] The sentence lengths and the page limit are as stated

The `does` sentence is 94 characters and `use_when` is 93, both under `MAX_SENTENCE_LENGTH` = 100 (`tests/test_capabilities.py:120`). The page's current limit is 1330 (`tests/docs/test_agent_overview_page.py:14`), so the 1380 target is arithmetic the design gets right. I could not count the page's words without a shell, so the 1313 figure is unverified.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 27182 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 106
- Tokens — prompt / cached / cache write / completion / reasoning: 5999191 / 5489685 / 509438 / 283239 / not computed
- Duration: 1169.9 s
- Cost: $1.25
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

Design revised 20261231. No further review was run.

- **Finding 1** — Fixed: D1's reason is now that a Codex install lacks the file and a Claude user can delete it.
- **Finding 2** — Fixed: D2 says line 1 is the `does` sentence word for word, and that the twin has `name: sq-overview` and a `description` starting with it. The note on `sq overview` moved to the paragraph after.
- **Finding 3** — Fixed: the key word is "Solution"; "Approach" alone is not one. Test case added.
- **Finding 4** — Fixed: the component table and the capability entry section name the page's `/sq:overview` bullet.
- **Finding 5** — Fixed: Roadmap takes initiatives whose `Status:` is `not_started` or `in_progress`, and D3 says what it holds when there are none. The thin project in the walkthrough now has statuses to match.
- **Finding 6** — Fixed: only stated risks and open questions count, not notes about the plan itself. The no-marker criterion now says the inputs must fill every source. Test case added.
- **Finding 7** — Fixed: new D9. An agent may start it only when the user asks. The recommended flag was not taken: it needs frontmatter where the capability test expects the `does` sentence, and other `/sq:` commands write files without it.
- **Finding 8** — Fixed: the provenance block has a Staleness line, "Not checked, because no graph was read".
- **Finding 9** — Fixed: the command lists `{index}-*` again directly before writing and takes the next free number.
- **Finding 10** — Fixed: an unreadable concept is a third stop in D4. A failed write is a test case: the error and no path.
- **Finding 11** — Fixed: the walkthrough removes the copy after validating it, and only if it made the copy.
- **Finding 12** — Fixed: the history, D5's examples, D2's naming rationale and the Arguments section are cut. The walkthrough keeps its commands, because the slice design guide requires runnable steps.
- **Finding 13** — Fixed: D8 compares with whitespace collapsed and allows one substitution. The `sq-onboard` precedent is gone.
- **Finding 14** — Fixed: the CHANGELOG bullet and the README section name both install commands, and walkthrough step 1 installs over release 0.26.16.
- **Finding 15** — Fixed: the provenance row says "described as planned", and the criterion and the walkthrough's check cover everything after the frontmatter. The file paths in the Source line are the one exception.
- **Finding 16** — Fixed: the Arguments section, the limit of six benefits and the three repeated test cases are cut. Data Flow stays, as the only place that gives the order of the steps.
- **Finding 17** — Fixed: "Most fields".
- **Finding 18** — Deferred to the task breakdown: D5 already gives the wording, and only Roadmap leaves deferred work out.
- **Finding 19** — Rejected: the design says the four slice plans are `complete`, which is the value to write.
- **Finding 20** — Deferred to the task breakdown: listing `000-*` is an instruction detail.
- **Finding 21** — Rejected: the file name is part of the plan's own naming rule, and the Source line shows it.
- **Finding 22** — Rejected: the design already says "as in `understand.md`", and the Generated by line carries the model id.
- **Finding 23** — Rejected: a note, and it asks only for added text.
- **Finding 24** — Fixed: the section is now `## Project overviews`, before `## Exit codes`.
- **Finding 25** — Fixed with finding 13.
- **Finding 26** — Partly fixed: the case for a typed argument is added. The others are decided in D3 to D5.
- **Finding 27** — Fixed with finding 14.
- **Finding 28** — Deferred to the task breakdown: Phase 6 writes the two fixtures.
- **Finding 29** — Fixed with finding 9: the number must be free whatever the topic.
- **Finding 30** — Fixed with finding 8.
- **Finding 31** — Rejected: a slash reads badly in a client's document, and the field is the same.
- **Finding 32** — Fixed: "run it and stop" is removed.
- **Finding 33** — Fixed with finding 5.
- **Finding 34** — Fixed with finding 10.
- **Finding 35** — Rejected: `Status:` is the plan's own statement, and reading the text after it would mean interpreting prose. The test case stays.
- **Finding 36** — Fixed: the walkthrough says "the five status words", so six initiatives is right. A missing status would add a marker, which that step must not have.
- **Finding 37** — Fixed with finding 11.
- **Finding 38** — Rejected: a note, and the tools are visible in the commands.
- **Finding 39** — Fixed: the `does` sentence names colleagues and says "planning documents".
- **Finding 40** — Fixed with finding 24.
- **Finding 41** — Rejected: an archived document is not a current input.
- **Findings 42, 43, 44, 45** — Pass; no change needed. The new sentences are still under 100 characters.
