---
docType: review
layer: project
reviewType: code
slice: overview-command
projectRules: [general.md, python.md, sql.md, testing.md]
project: squadron
verdict: PASS
verdictSource: derived
sourceDocument: project-documents/user/slices/365-slice.overview-command.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261231
dateUpdated: 20261231
reviewedSha: ccb69e7040302b54a9456def44029b137afa14b4
reviewedTree: 373c1b73bf10877a6f996fdf992461a837f41c17
reviewedBlob: 848201dc0be64fb1d10658a49575e60586677f6d
reviewedBlobCurrent: true
injected: []
filesRead:
  - "commands/sq/overview.md"
  - "commands/agents/sq-overview/SKILL.md"
  - "commands/sq/onboard.md"
  - "src/squadron/data/capabilities.toml"
  - "project-documents/user/slices/365-slice.overview-command.md"
  - "tests/cli/test_onboard_surfaces.py"
  - "commands/analysis/understand.md"
  - "docs/AGENT-OVERVIEW.md"
  - "README.md"
searches:
  - "list_files commands/**/*.md in ."
  - "grep describe-project|sq:overview|sq-overview|overview\\.md in ."
  - "grep 365|overview in /Users/manta/source/repos/manta/squadron/project-documents/user/slices"
  - "grep commands/|sq-overview|sq-onboard|install.commands|agents in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep def read_skill_frontmatter in /Users/manta/source/repos/manta/squadron/src/squadron/skills/pack_layouts.py"
  - "grep EXPECTED_FILES|sq-overview|agents|SKILL in /Users/manta/source/repos/manta/squadron/tests/cli/test_install_commands.py"
  - "grep _MAX_WORDS|1330|1380|word in /Users/manta/source/repos/manta/squadron/tests/docs/test_agent_overview_page.py"
  - "grep sq:onboard|sq:summary|sq:pr\\b|sq-onboard|install-commands in /Users/manta/source/repos/manta/squadron"
  - "grep line-length in /Users/manta/source/repos/manta/squadron/pyproject.toml"
  - "grep \\*\\*/sq:overview\\*\\*|Status: in /Users/manta/source/repos/manta/squadron/project-documents/user/project-guides/001-initiative-plan.squadron.md"
turns: 20
promptTokens: 281609
cachedTokens: 185609
cacheWriteTokens: 95990
completionTokens: 6958
durationSeconds: 45.0
costUsd: 0.472532
runId: run-20261231-p6-04e2bcf8
squadronVersion: 0.26.16
findings:
  - id: F001
    severity: pass
    category: test-debt
    summary: "The new tests match the files they guard"
    location: "tests/cli/test_overview_surfaces.py"
  - id: F002
    severity: pass
    category: consistency-rot
    summary: "Expected lists and word limit are updated consistently"
    location: "src/squadron/data/capabilities.toml:75-79"
  - id: F003
    severity: note
    category: correctness
    summary: "Project name is undefined when slice plans disagree"
    location: "commands/sq/overview.md:39-41"
  - id: F004
    severity: note
    category: test-debt
    summary: "A missing heading table fails with a bare `StopIteration`"
    location: "tests/cli/test_overview_surfaces.py:59-63"
---

# Review: code — slice 365

**Verdict:** PASS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 4 findings | $0.4725 |

## Findings

### [PASS] The new tests match the files they guard

- **Same instruction:** `commands/sq/overview.md` and `commands/agents/sq-overview/SKILL.md` match apart from the command form, as far as reading them shows.
- **Headings and marker:** the first `Heading` table lists the nine headings in the expected order. The marker line matches the one in `commands/analysis/understand.md`.
- **Onboarding sentence:** the test at `tests/cli/test_onboard_surfaces.py:59` checks the sentence that is in both onboarding files, and that it comes before the `notices` hand-off.

Reviewer: sonnet-high

### [PASS] Expected lists and word limit are updated consistently

The `describe-project` entry sits after `onboard-project`, matching the order in `tests/test_capabilities.py`. `docs/AGENT-OVERVIEW.md` carries both of its sentences and the `/sq:overview` bullet. The design explains why the word limit in `tests/docs/test_agent_overview_page.py:14` rose from 1330 to 1380.

Reviewer: sonnet-high

### [NOTE] Project name is undefined when slice plans disagree

Without an initiative plan, every slice plan is read. Step 5 says to use "the plan's `project` field", but does not say what to do if the slice plans give different names. The name picks which concept file is read, so two runs could differ. The same text is at `commands/agents/sq-overview/SKILL.md:44-46`. This only matters if a project's plans are inconsistent.

Reviewer: sonnet-high

### [NOTE] A missing heading table fails with a bare `StopIteration`

`_heading_column` calls `next()` with no default. If a command file loses its `Heading` table, the test still fails, but the error does not say what is missing. An assertion with a message would, as `_codex_instruction` already does for a missing title.

Reviewer: sonnet-high

### Run Digest

- Response length: 2068 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 20
- Tokens — prompt / cached / cache write / completion / reasoning: 281609 / 185609 / 95990 / 6958 / not computed
- Duration: 45.0 s
- Cost: $0.47
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
